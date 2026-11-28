"""Offline regression tests for merge gating and checkpointed PR integration."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import orchestrator as core
import integration_worker as integ
import review_worker as rev
from test_review_loop import MockCfg


def git(repo: Path, *args: str) -> str:
    p = subprocess.run(["git", "-C", str(repo), *args], text=True,
                       capture_output=True, check=True)
    return p.stdout.strip()


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = MockCfg(Path(self.tmp.name))
        self.cfg.max_unmerged_coding_prs = 1

    def test_open_unmerged_pr_blocks_next_coding_ticket(self):
        prs = [{"number": 14, "headRefName": "codex/SSG-14", "baseRefName": "main",
                "isCrossRepository": False}]
        with patch.object(core, 'run_command', return_value=json.dumps(prs)):
            allowed, reason = core.coding_gate(self.cfg)
        self.assertFalse(allowed)
        self.assertIn('SSG-14', reason)

    def test_gate_opens_when_predecessor_merged_and_pr_closed(self):
        with patch.object(core, 'run_command', return_value='[]'):
            self.assertTrue(core.coding_gate(self.cfg)[0])

    def test_does_not_count_manual_prs_or_unrelated_base(self):
        prs = [
            {"number": 17, "headRefName": "feature/manual", "baseRefName": "main"},
            {"number": 18, "headRefName": "codex/SSG-18", "baseRefName": "dev"},
        ]
        with patch.object(core, 'run_command', return_value=json.dumps(prs)):
            self.assertTrue(core.coding_gate(self.cfg)[0])

    def test_refuses_to_claim_ticket_when_github_unavailable(self):
        with patch.object(core, 'run_command', side_effect=RuntimeError('gh unavailable')):
            with self.assertRaisesRegex(RuntimeError, 'gh unavailable'):
                core.coding_gate(self.cfg)


class IntegrationTests(unittest.TestCase):
    """Create a real local Git remote; no GitHub/Jira/Codex network calls."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.remote = self.root / 'remote.git'
        self.repo = self.root / 'checkout'
        subprocess.run(['git', 'init', '--bare', str(self.remote)], check=True, capture_output=True)
        subprocess.run(['git', 'clone', str(self.remote), str(self.repo)], check=True, capture_output=True)
        git(self.repo, 'config', 'user.name', 'Test Bot')
        git(self.repo, 'config', 'user.email', 'bot@example.test')
        git(self.repo, 'checkout', '-b', 'main')
        (self.repo / 'logic.txt').write_text('base\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'Initial')
        git(self.repo, 'push', '-u', 'origin', 'main')
        git(self.repo, 'checkout', '-b', 'codex/SSG-14')
        (self.repo / 'logic.txt').write_text('PR change\n')
        (self.repo / 'feature.txt').write_text('SSG14 unique\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'Implement SSG14')
        git(self.repo, 'push', '-u', 'origin', 'codex/SSG-14')
        self.pr_sha = git(self.repo, 'rev-parse', 'HEAD')
        git(self.repo, 'checkout', 'main')
        (self.repo / 'logic.txt').write_text('SSG13 implementation\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'Merge SSG13')
        git(self.repo, 'push', 'origin', 'main')
        self.main_sha = git(self.repo, 'rev-parse', 'HEAD')
        self.cfg = MockCfg(self.root)
        self.cfg.repo = self.repo
        self.info = {
            'number': 14, 'state': 'open', 'merged_at': None,
            'head': {'sha': self.pr_sha, 'ref': 'codex/SSG-14',
                     'repo': {'full_name': 'org/repo'}},
            'base': {'ref': 'main'},
        }
        self.s = rev.create_pr_state(self.cfg, 'org/repo', self.info)
        self.env = patch.dict(os.environ, {'AUTO_REVIEW_ENABLED': 'true', 'AUTO_PR_INTEGRATION': 'true',
                                            'MAX_INTEGRATION_TEST_REPAIRS': '2'})
        self.env.start()
        self.addCleanup(self.env.stop)

    def _agent(self, cfg, state, path, prompt, role, output):
        self.assertEqual(role, 'integration')
        self.assertIn('duplicate', prompt)
        # Simulate Codex resolving conflict without discarding either feature.
        (path / 'logic.txt').write_text('SSG13 implementation + SSG14 unique integration\n')
        git(path, 'add', 'logic.txt')
        state['integration_completed'] = True
        rev.persist(cfg, state)

    def _remote_pr(self, cfg, repo, number):
        sha = subprocess.run(['git', '--git-dir', str(self.remote), 'rev-parse',
                              'refs/heads/codex/SSG-14'], check=True,
                             text=True, capture_output=True).stdout.strip()
        return {**self.info, 'head': {**self.info['head'], 'sha': sha}}

    def test_conflict_and_duplicate_reconciliation_updates_same_pr(self):
        behind, sha = integ.needs_integration(self.cfg, self.info)
        self.assertTrue(behind)
        self.assertEqual(sha, self.main_sha)
        self.assertTrue(integ.maybe_start(self.cfg, self.s, self.info, rev))
        self.assertEqual(self.s['stage'], 'integrate_prepare')
        integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'integrate')
        path = rev.review_dir(self.cfg) / 'worktrees' / f"{self.s['key']}-integration"
        self.assertTrue(git(path, 'ls-files', '-u'))  # real merge conflict
        with patch.object(rev, 'agent_run', side_effect=self._agent):
            integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'integrate_verify')
        with patch.object(rev, 'verify_fix', return_value=(0, 'all tests passed',
                                                           self.root / 'test.log')):
            integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'integrate_commit')
        # No remote update until verification has succeeded.
        self.assertEqual(self._remote_pr(self.cfg, 'org/repo', 14)['head']['sha'], self.pr_sha)
        integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'integrate_push')
        integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'integrate_recheck')
        with patch.object(rev, 'pr_info', side_effect=self._remote_pr), \
             patch.object(rev, 'repository_name', return_value='org/repo'):
            integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'review')
        self.assertIsNone(self.s['reviewed_sha'])
        self.assertFalse(integ.needs_integration(self.cfg, self._remote_pr(self.cfg, 'org/repo', 14))[0])
        # The existing PR branch was updated with a merge commit, and both
        # the independent ticket and the predecessor are present.
        sha = self._remote_pr(self.cfg, 'org/repo', 14)['head']['sha']
        git(self.repo, 'fetch', 'origin', 'codex/SSG-14')
        self.assertEqual(git(self.repo, 'show', f'{sha}:feature.txt'), 'SSG14 unique')
        self.assertIn('SSG13 implementation', git(self.repo, 'show', f'{sha}:logic.txt'))

    def test_external_branch_push_stops_integration_before_push(self):
        integ.maybe_start(self.cfg, self.s, self.info, rev)
        integ.perform_stage(self.cfg, self.s, rev)
        with patch.object(rev, 'agent_run', side_effect=self._agent):
            integ.perform_stage(self.cfg, self.s, rev)
        with patch.object(rev, 'verify_fix', return_value=(0,'ok',self.root/'log')):
            integ.perform_stage(self.cfg, self.s, rev)
        integ.perform_stage(self.cfg, self.s, rev)  # integration commit
        # A separate developer pushes another commit to the PR branch.
        git(self.repo, 'checkout', 'codex/SSG-14')
        (self.repo / 'external.txt').write_text('human push\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'Human changes')
        git(self.repo, 'push', 'origin', 'codex/SSG-14')
        with self.assertRaisesRegex(core.WorkerError, 'updated externally'):
            integ.perform_stage(self.cfg, self.s, rev)
        self.assertEqual(self.s['stage'], 'integrate_push')

    def test_passed_review_is_reopened_if_main_advanced(self):
        self.s.update(stage='passed', reviewed_sha=self.pr_sha, review_rounds=2,
                      result={'verdict': 'pass'})
        rev.persist(self.cfg, self.s)
        captured = []
        with patch.object(rev, 'repository_name', return_value='org/repo'), \
             patch.object(rev, 'pr_info', side_effect=self._remote_pr), \
             patch.object(core, 'all_jobs', return_value=[]), \
             patch.object(core, 'single_worker_lock', return_value=__import__('contextlib').nullcontext()), \
             patch.object(rev, '_drive_review_state',
                          side_effect=lambda cfg, s, mins: captured.append(s['stage'])):
            rev.review_run(self.cfg, pr=14, max_minutes=1)
        self.assertEqual(captured, ['integrate_prepare'])
        self.assertEqual(self.s['review_rounds'], 2)
        self.assertEqual(self.s['reviewed_sha'], self.pr_sha)

    def test_review_stage_switches_to_integration_before_agent_b(self):
        with patch.object(rev, 'repository_name', return_value='org/repo'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'agent_run', side_effect=AssertionError('Must integrate before reviewing')):
            rev.perform(self.cfg, self.s, auto_advance=False)
        self.assertEqual(self.s['stage'], 'integrate_prepare')

    def test_dry_run_does_not_modify_checkpoint(self):
        self.assertTrue(integ.maybe_start(self.cfg, self.s, self.info, rev, dry_run=True))
        self.assertEqual(self.s['stage'], 'review')
        self.assertFalse(rev.review_state_file(self.cfg, self.s['key']).exists())


if __name__ == '__main__':
    unittest.main()
