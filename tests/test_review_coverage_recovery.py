"""Regression tests for gap-aware repair and recovery of completed v2 reports."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import orchestrator as core
import review_worker as rev
from test_review_loop import MockCfg
from test_review_completeness import finding, result


class CoverageRecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cfg = MockCfg(self.root)
        self.sha = 'a' * 40
        self.info = {'number': 12, 'state': 'open', 'merged_at': None,
                     'head': {'sha': self.sha, 'ref': 'codex/SSG-4', 'repo': {'full_name': 'a/b'}},
                     'base': {'ref': 'main'}, 'changed_files': 1}
        self.s = rev.create_state(self.cfg, {'key': 'SSG-4', 'branch': 'codex/SSG-4',
                                            'pr_url': 'https://github.com/a/b/pull/12'})
        self.logs = rev.review_dir(self.cfg) / 'logs'
        self.logs.mkdir()
        self.checkout = self.root / 'checkout'
        self.checkout.mkdir()
        env = patch.dict(os.environ, {'AUTO_PR_INTEGRATION': 'false', 'MAX_AUTO_REVIEW_FIXES': '5'})
        env.start()
        self.addCleanup(env.stop)
        self.report = result([finding(1, 'medium'), finding(2, 'medium')], gaps=['Native evidence outstanding'])
        self.out = self.logs / 'SSG-4.review.json'
        self.out.write_text(json.dumps(self.report))
        (self.logs / 'SSG-4.review-context.json').write_text(json.dumps({'head_sha': self.sha}))
        self.s.update(stage='manual', error=f'Material review coverage gaps; inspect {self.out} before approval or repair',
                      failure_kind='manual', review_running_sha=self.sha, review_completed=True, review_contract_version=2,
                      review_rounds=4, fix_rounds=4, active_pid=None)
        rev.persist(self.cfg, self.s)

    def resume(self, info=None):
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info if info is None else info), \
             patch.object(core, 'Jira') as jira:
            jira.return_value.issue.return_value = {'fields': {'status': {'name': 'In Review'}}}
            rev.review_resume_coverage(self.cfg, 'SSG-4')

    def test_recover_reuses_report_and_preserves_counters(self):
        raw = self.out.read_bytes()
        self.resume()
        s = rev.load_state(self.cfg, 'SSG-4')
        self.assertEqual(s['stage'], 'review')
        self.assertEqual(s['review_rounds'], 4)
        self.assertEqual(s['fix_rounds'], 4)
        self.assertTrue(s['review_completed'])
        self.assertEqual(self.out.read_bytes(), raw)
        backups = list(self.logs.glob('SSG-4.coverage-recovery.*.json'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(backups[0].read_text())['stage'], 'manual')
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'begin_worktree', return_value=self.checkout), \
             patch.object(core, 'run_command', return_value=self.sha), \
             patch.object(rev, 'publish_review') as publish, \
             patch.object(rev, 'agent_run') as agent:
            rev.perform(self.cfg, s, auto_advance=False)
        agent.assert_not_called()
        publish.assert_called_once()
        self.assertEqual(s['stage'], 'fix_prepare')
        self.assertEqual(s['review_rounds'], 5)
        self.assertEqual(s['fix_rounds'], 4)
        self.assertEqual(s['review_history'][-1]['result']['coverage_gaps'], self.report['coverage_gaps'])
        with patch.object(rev, 'gh_pages', return_value=[]):
            batch = json.loads(rev.prepare_fix_batch(self.cfg, s, 'a/b', self.logs).read_text())
        self.assertEqual(batch['blocking_finding_count'], 2)
        self.assertEqual(batch['coverage_gaps'], self.report['coverage_gaps'])

    def test_changed_head_refused(self):
        before = rev.review_state_file(self.cfg, 'SSG-4').read_bytes()
        other = {**self.info, 'head': {**self.info['head'], 'sha': 'b' * 40}}
        with self.assertRaisesRegex(ValueError, 'HEAD changed'):
            self.resume(other)
        self.assertEqual(rev.review_state_file(self.cfg, 'SSG-4').read_bytes(), before)

    def test_unrelated_manual_stop_refused(self):
        self.s['error'] = 'GitHub CI checks failed'
        rev.persist(self.cfg, self.s)
        with self.assertRaisesRegex(ValueError, 'specific completed-review'):
            self.resume()

    def test_pass_with_gaps_still_fails_closed(self):
        self.out.write_text(json.dumps(result([], gaps=['Unreviewed code'])))
        with self.assertRaisesRegex(core.WorkerError, 'Material review coverage gaps'):
            rev.load_result(self.out, require_extended=True)
        self.s.update(stage='publish', reviewed_sha=self.sha, result=result([], gaps=['Unreviewed code']))
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'publish_review') as publish, \
             patch.object(rev, 'pr_checks') as ci:
            rev.perform(self.cfg, self.s)
        self.assertEqual(self.s['stage'], 'manual')
        publish.assert_not_called()
        ci.assert_not_called()

    def test_recovery_does_not_waive_fix_budget(self):
        self.resume()
        s = rev.load_state(self.cfg, 'SSG-4')
        with patch.dict(os.environ, {'MAX_AUTO_REVIEW_FIXES': '4'}), \
             patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'begin_worktree', return_value=self.checkout), \
             patch.object(core, 'run_command', return_value=self.sha), \
             patch.object(rev, 'publish_review'), \
             patch.object(rev, 'agent_run') as agent:
            rev.perform(self.cfg, s)
        self.assertEqual(s['stage'], 'manual')
        self.assertEqual(s['error'], rev._FIX_BUDGET_EXHAUSTED)
        self.assertEqual(s['fix_rounds'], 4)
        agent.assert_not_called()

    def test_invalid_prior_dispositions_not_bypassed_by_gaps(self):
        previous = {'result': result([finding(9)])}
        with self.assertRaisesRegex(core.WorkerError, 'every previous'):
            rev.load_result(self.out, previous=previous, require_extended=True)
