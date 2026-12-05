"""Offline checks for Jira-independent GitHub PR review selection/safety."""
from contextlib import nullcontext
from io import StringIO
from pathlib import Path
from contextlib import redirect_stdout
import os
import tempfile
import unittest
from unittest.mock import patch

import orchestrator as core
import review_worker as rev
from test_review_loop import MockCfg


class PRReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cfg = MockCfg(Path(tmp.name))
        self.repo = 'my-org/my-repo'
        self.sha = 'a' * 40
        self.other = 'b' * 40
        self.info = {
            'number': 25, 'state': 'open', 'merged_at': None,
            'head': {'ref': 'feature/manual', 'sha': self.sha, 'repo': {'full_name': self.repo}},
            'base': {'ref': 'main'}, 'changed_files': 2,
        }
        enabled = patch.dict(os.environ, {'AUTO_REVIEW_ENABLED':'true', 'MAX_AUTO_REVIEW_FIXES':'3', 'AUTO_PR_INTEGRATION':'false'})
        enabled.start()
        self.addCleanup(enabled.stop)
        self.lock = patch.object(core, 'single_worker_lock', return_value=nullcontext())
        self.lock.start()
        self.addCleanup(self.lock.stop)

    def test_new_pr_creates_namespaced_state_without_jira(self):
        with patch.object(core, 'all_jobs', return_value=[]):
            state = rev.find_pr_state(self.cfg, self.repo, 25, self.info, persist_new=True)
        self.assertEqual(state['source'], 'github')
        self.assertIsNone(state['jira_key'])
        self.assertEqual(state['pr_number'], 25)
        self.assertTrue(state['key'].startswith('PR-'))
        self.assertEqual(rev.load_state(self.cfg, state['key']), state)
        self.assertNotEqual(rev.pr_state_key(self.repo, 25), rev.pr_state_key('elsewhere/repo', 25))

    def test_cli_pr_review_works_without_jira_client(self):
        captured = []
        with patch.object(rev, 'repository_name', return_value=self.repo), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(core, 'all_jobs', return_value=[]), \
             patch.object(core, 'Jira', side_effect=AssertionError('Must not use Jira')), \
             patch.object(rev, '_drive_review_state', side_effect=lambda cfg, s, mins: captured.append(s)):
            rev.review_run(self.cfg, pr=25, max_minutes=1)
        self.assertEqual(len(captured), 1)
        self.assertEqual(captured[0]['source'], 'github')
        self.assertIsNone(captured[0]['jira_key'])

    def test_reuses_existing_jira_state_instead_of_creating_second_review(self):
        job = {'key': 'SSG-10', 'stage': 'complete',
               'pr_url': f'https://github.com/{self.repo}/pull/25', 'branch': 'feature/manual'}
        existing = rev.create_state(self.cfg, job)
        rev.persist(self.cfg, existing)
        with patch.object(core, 'all_jobs', return_value=[job]):
            got = rev.find_pr_state(self.cfg, self.repo, 25, self.info, persist_new=True)
        self.assertEqual(got['key'], 'SSG-10')
        self.assertEqual(len(list(rev.review_dir(self.cfg).glob('*.json'))), 1)

    def test_uses_jira_coding_checkpoint_if_review_state_not_created_yet(self):
        job = {'key':'SSG-10', 'stage':'complete',
               'pr_url':f'https://github.com/{self.repo}/pull/25', 'branch':'feature/manual'}
        with patch.object(core, 'all_jobs', return_value=[job]):
            got = rev.find_pr_state(self.cfg, self.repo, 25, self.info, persist_new=True)
        self.assertEqual(got['key'], 'SSG-10')
        self.assertEqual(got['source'], 'jira')

    def test_dry_run_does_not_write_review_checkpoint(self):
        with patch.object(rev, 'repository_name', return_value=self.repo), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(core, 'all_jobs', return_value=[]), \
             patch.object(rev, '_drive_review_state', side_effect=AssertionError('Dry run must not execute')):
            rev.review_run(self.cfg, pr=25, max_minutes=1, dry_run=True)
        self.assertEqual(list(rev.review_dir(self.cfg).glob('*.json')), [])

    def test_pushed_commit_invalidates_prior_pass_but_preserves_history(self):
        state = rev.create_pr_state(self.cfg, self.repo, self.info)
        state.update(stage='passed', reviewed_sha=self.sha, review_running_sha=self.sha,
                     review_rounds=2, fix_rounds=1, result={'verdict':'pass'})
        rev.persist(self.cfg, state)
        updated = {**self.info, 'head': {**self.info['head'], 'sha': self.other}}
        observed = []
        with patch.object(rev, 'repository_name', return_value=self.repo), \
             patch.object(rev, 'pr_info', return_value=updated), \
             patch.object(core, 'all_jobs', return_value=[]), \
             patch.object(rev, '_drive_review_state', side_effect=lambda cfg, s, mins: observed.append(dict(s))):
            rev.review_run(self.cfg, pr=25, max_minutes=1)
        self.assertEqual(observed[0]['stage'], 'review')
        self.assertIsNone(observed[0]['result'])
        self.assertEqual(observed[0]['review_rounds'], 2)
        self.assertEqual(observed[0]['fix_rounds'], 1)

    def test_external_push_after_exhausted_budget_rechecks_without_resetting_counter(self):
        state = rev.create_pr_state(self.cfg, self.repo, self.info)
        state.update(stage='manual', error='Automatic review fix budget exhausted',
                     fix_rounds=3, reviewed_sha=self.sha,
                     result={'verdict':'changes_requested', 'summary':'bad', 'findings':[]})
        self.assertTrue(rev.reset_for_new_head(self.cfg, state, self.other))
        self.assertEqual(state['stage'], 'review')
        self.assertEqual(state['fix_rounds'], 3)

    def test_other_manual_stop_is_never_overridden(self):
        state = rev.create_pr_state(self.cfg, self.repo, self.info)
        state.update(stage='manual', error='CI failing; human inspection required', reviewed_sha=self.sha)
        self.assertFalse(rev.reset_for_new_head(self.cfg, state, self.other))
        self.assertEqual(state['stage'], 'manual')

    def test_mid_fix_remote_push_preserves_workspace_and_does_not_push(self):
        state = rev.create_pr_state(self.cfg, self.repo, self.info)
        state.update(stage='fix_verify', reviewed_sha=self.sha)
        self.info['head']['sha'] = self.other
        with patch.object(rev, 'repository_name', return_value=self.repo), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(core, 'run_command', side_effect=AssertionError('No Git operations permitted')):
            rev.perform(self.cfg, state, auto_advance=True)
        self.assertEqual(state['stage'], 'manual')
        self.assertIn('changed externally', state['error'])

    def test_github_only_ci_does_not_contact_jira(self):
        state = rev.create_pr_state(self.cfg, self.repo, self.info)
        state.update(stage='ci', reviewed_sha=self.sha, result={'verdict':'pass'})
        with patch.object(rev, 'repository_name', return_value=self.repo), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'pr_checks', return_value='passed'), \
             patch.object(rev, 'delivery_host_verification', return_value={'outcome':'pass'}), \
             patch.object(core, 'Jira', side_effect=AssertionError('Jira must be optional')):
            rev.perform(self.cfg, state, auto_advance=True)
        self.assertEqual(state['stage'], 'passed')

    def test_all_reviews_multiple_prs_and_skips_unsupported_base(self):
        first = dict(self.info)
        second = {**self.info, 'number': 26,
                  'head': {**self.info['head'], 'ref': 'feature/second'}}
        invalid = {**self.info, 'number': 27, 'base': {'ref': 'different-base'}}
        seen = []
        def pr_data(cfg, repo, number):
            return {25:first,26:second,27:invalid}[number]
        with patch.object(rev, 'repository_name', return_value=self.repo), \
             patch.object(rev, 'list_open_prs', return_value=[25, 27, 26]), \
             patch.object(rev, 'pr_info', side_effect=pr_data), \
             patch.object(core, 'all_jobs', return_value=[]), \
             patch.object(rev, '_drive_review_state', side_effect=lambda cfg, s, mins: seen.append(s['pr_number'])):
            rev.review_run(self.cfg, all_prs=True, max_minutes=2)
        self.assertEqual(seen, [25,26])

    def test_refuses_fork_prs_for_auto_fix(self):
        info = {**self.info, 'head': {**self.info['head'], 'repo': {'full_name':'someone/fork'}}}
        with self.assertRaisesRegex(core.WorkerError, 'Fork'):
            rev.validate_pr_target(self.cfg, self.repo, info)

    def test_config_can_load_github_only_without_any_jira_secrets(self):
        with patch.dict(os.environ, {'JIRA_BASE_URL':'','JIRA_PROJECT_KEY':'', 'JIRA_EMAIL':'',
                                     'JIRA_API_TOKEN':'','REPO_PATH':str(self.cfg.repo),
                                     'CHECK_COMMAND':'flutter test'}, clear=True):
            cfg = core.Config.from_env(require_jira=False)
            self.assertEqual(cfg.project, '')
            self.assertEqual(cfg.repo, self.cfg.repo.resolve())
            with self.assertRaises(ValueError):
                core.Config.from_env()

if __name__ == '__main__':
    unittest.main()
