"""Offline regression tests for continuous review-run and durable recovery."""
from contextlib import nullcontext, redirect_stdout
from io import StringIO
from datetime import timedelta
import json
from pathlib import Path
import os
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import orchestrator as core
import review_worker as rev
from test_review_loop import MockCfg


class ReviewRunTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cfg = MockCfg(self.root)
        self.sha = 'a' * 40
        self.other_sha = 'b' * 40
        self.job = {'key':'SSG-8','stage':'complete', 'pr_url':'https://github.com/a/b/pull/12',
                    'branch':'codex/SSG-8'}
        self.s = rev.create_state(self.cfg, self.job)
        self.info = {'state':'open','merged_at':None,
                     'head':{'sha':self.sha, 'ref':'codex/SSG-8', 'repo':{'full_name':'a/b'}},
                     'base':{'ref':'main'}, 'changed_files':1}
        self.enabled = patch.dict(os.environ, {'AUTO_REVIEW_ENABLED':'true',
                                                'MAX_AUTO_REVIEW_FIXES':'2',
                                                'MAX_CI_TEST_REPAIRS':'1',
                                                'MAX_REVIEW_TEST_REPAIRS':'2', 'AUTO_PR_INTEGRATION':'false'})
        self.enabled.start()
        self.addCleanup(self.enabled.stop)

    def run_mocked(self, *, perform, issue_key='SSG-8', max_minutes=1):
        class Jira:
            def __init__(self,cfg): pass
            def issue(self,key): return {'fields':{'status':{'name':'In Review'}}}
        with patch.object(core,'single_worker_lock',return_value=nullcontext()), \
             patch.object(core,'all_jobs',return_value=[self.job]), \
             patch.object(core,'Jira',Jira), \
             patch.object(rev,'load_state',return_value=self.s), \
             patch.object(rev,'repository_name',return_value='a/b'), \
             patch.object(rev,'pr_info',return_value=self.info), \
             patch.object(rev,'gh_json',return_value=self.info), \
             patch.object(rev,'perform',side_effect=perform) as call:
            rev.review_run(self.cfg,issue_key=issue_key,max_minutes=max_minutes)
            return call

    def test_immediate_check_when_existing_head_wait_is_already_satisfied(self):
        self.s.update(stage='recheck', error='Waiting for GitHub PR head to reflect the pushed fix',
                      next_retry_at=(core.utcnow() + timedelta(hours=1)).isoformat())
        def finished(cfg, state, **kw):
            self.assertTrue(kw['auto_advance'])
            rev.stage_to(cfg,state,'passed')
        with patch.object(rev.time,'sleep') as sleep:
            called = self.run_mocked(perform=finished)
        self.assertEqual(called.call_count,1)
        sleep.assert_not_called()
        self.assertEqual(self.s['stage'],'passed')

    def test_immediate_check_when_ci_has_already_passed(self):
        self.s.update(stage='ci', error='Waiting for GitHub CI checks',
                      next_retry_at=(core.utcnow() + timedelta(hours=1)).isoformat())
        with patch.object(rev.time,'sleep') as sleep:
            called = self.run_mocked(perform=lambda cfg,s,**kw: rev.stage_to(cfg,s,'passed'))
        self.assertEqual(called.call_count,1)
        sleep.assert_not_called()

    def test_pr_head_reads_use_fresh_requests(self):
        with patch.object(rev, 'gh_json', return_value=self.info) as read, \
             patch.object(rev.time, 'time_ns', side_effect=[10, 11]):
            rev.pr_info(self.cfg, 'a/b', 12)
            rev.pr_info(self.cfg, 'a/b', 12)
        self.assertEqual(read.call_args_list[0].args[1:], (
            'api', '--header', 'Cache-Control: no-cache', 'repos/a/b/pulls/12?head_check=10'))
        self.assertTrue(read.call_args_list[1].args[-1].endswith('head_check=11'))

    def test_external_wait_checkpoints_use_poll_delay(self):
        now = core.utcnow()
        with patch.object(core, 'utcnow', return_value=now), \
             patch.dict(os.environ, {'REVIEW_HEAD_POLL_SECONDS': '3',
                                     'REVIEW_CI_POLL_SECONDS': '15', 'REVIEW_RETRY_SECONDS': '600'}):
            for code, seconds in [('pr_head_pending', 3), ('integration_head_pending', 3),
                                  ('ci_pending', 15), ('engineering_prerequisite', 600)]:
                with self.subTest(code=code):
                    rev.wait_for(self.cfg, self.s, 'Waiting', code=code)
                    self.assertEqual(self.s['next_retry_at'], (now + timedelta(seconds=seconds)).isoformat())

    def test_failed_ci_stop_can_be_rechecked_on_same_revision(self):
        self.s.update(stage='manual', stop_reason='ci_failed', failure_kind='manual',
                      reviewed_sha=self.sha, result={'verdict': 'pass', 'findings': []})
        def process(cfg, state, **kwargs):
            self.assertEqual(state['stage'], 'ci')
            self.assertEqual(state['reviewed_sha'], self.sha)
            rev.stage_to(cfg, state, 'passed')
        self.assertEqual(self.run_mocked(perform=process).call_count, 1)

    def test_prepass_ci_dispatches_once_and_matches_the_exact_run(self):
        workflow = 'flutter_quality.yml'
        self.s.update(reviewed_sha=self.sha, result={'verdict': 'pass', 'findings': []})
        with patch.object(rev, 'gh_json', return_value=[]) as read, \
             patch.object(core, 'run_command') as dispatch:
            status = rev.prepass_ci_status(self.cfg, self.s, 'a/b', self.info, workflow)
            self.assertEqual(status, 'pending')
            request = self.s['prepass_ci']
            self.assertIn(f'expected_sha={self.sha}', dispatch.call_args.args[0])
            self.assertEqual(dispatch.call_count, 1)
            self.assertEqual(rev.prepass_ci_status(self.cfg, self.s, 'a/b', self.info, workflow), 'pending')
            self.assertEqual(dispatch.call_count, 1)

        matched = {'databaseId': 123, 'headSha': self.sha, 'displayTitle': request['request_id']}
        run = {**matched, 'status': 'completed', 'conclusion': 'success', 'url': 'https://github.com/a/b/actions/runs/123'}
        with patch.object(rev, 'gh_json', side_effect=[[matched], run]), \
             patch.object(core, 'run_command') as dispatch:
            self.assertEqual(rev.prepass_ci_status(self.cfg, self.s, 'a/b', self.info, workflow), 'passed')
            dispatch.assert_not_called()
        self.assertEqual(self.s['prepass_ci']['run_id'], 123)
        with patch.object(rev, 'gh_json', return_value={**run, 'headSha': self.other_sha}), \
             self.assertRaisesRegex(core.WorkerError, 'does not match'):
            rev.prepass_ci_status(self.cfg, self.s, 'a/b', self.info, workflow)
        self.s['result'] = {'verdict': 'changes_requested', 'findings': [{'severity': 'high'}]}
        with patch.object(rev, 'gh_json') as read, self.assertRaisesRegex(core.WorkerError, 'pre-pass'):
            rev.prepass_ci_status(self.cfg, self.s, 'a/b', self.info, workflow)
        read.assert_not_called()

    def test_failed_prepass_run_can_supply_logs_for_automatic_test_repair(self):
        self.s.update(reviewed_sha=self.sha, prepass_ci={'sha': self.sha, 'run_id': 12})
        job = {'id': 34, 'run_id': 12, 'head_sha': self.sha, 'status': 'completed',
               'conclusion': 'failure', 'steps': [{'name': 'Test', 'conclusion': 'failure'}]}
        run = {'headSha': self.sha, 'jobs': [{'databaseId': 34, 'conclusion': 'failure'}]}
        with patch.object(rev, 'gh_json', side_effect=[run, job]), \
             patch.object(rev, 'pr_check_rollup') as rollup, \
             patch.object(core, 'run_command', return_value='Some tests failed: Test failed'):
            failures = rev.ci_test_failures(self.cfg, 'a/b', self.s, self.info)
        rollup.assert_not_called()
        self.assertEqual([f['job_id'] for f in failures], ['34'])

    def test_prepass_ci_waits_before_delivery_and_repairs_failed_tests(self):
        self.s.update(stage='ci', reviewed_sha=self.sha, review_rounds=1,
                      result={'verdict': 'pass', 'findings': []})
        failure = [{'job_id': '34', 'failed_steps': ['Test'], 'log': 'Some tests failed.'}]
        with patch.dict(os.environ, {'REVIEW_CI_WORKFLOW': 'flutter_quality.yml'}), \
             patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'current_controller_blockers', return_value=[]), \
             patch.object(rev, 'prepass_ci_status', side_effect=['pending', 'failed']) as status, \
             patch.object(rev, 'pr_checks') as rollup, \
             patch.object(rev, 'ci_test_failures', return_value=failure), \
             patch.object(rev, 'record_delivery') as deliver:
            rev.perform(self.cfg, self.s)
            self.assertEqual(self.s['stage'], 'ci')
            self.assertEqual(self.s['stop_reason'], 'ci_pending')
            deliver.assert_not_called()
            rev.perform(self.cfg, self.s)
            self.assertEqual(self.s['stage'], 'ci_test_repair')
            self.assertEqual(self.s['ci_test_repairs'], 1)
            deliver.assert_not_called()
            rollup.assert_not_called()

        # Success still requires host verification on the exact reviewed SHA.
        self.s.update(stage='ci', reviewed_sha=self.sha, result={'verdict': 'pass', 'findings': []})
        with patch.dict(os.environ, {'REVIEW_CI_WORKFLOW': 'flutter_quality.yml'}), \
             patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'current_controller_blockers', return_value=[]), \
             patch.object(rev, 'prepass_ci_status', return_value='passed'), \
             patch.object(rev, 'delivery_host_verification', return_value={'outcome': 'pass'}) as host, \
             patch.object(rev, 'forget_worktree'), patch.object(core, 'Jira'):
            rev.perform(self.cfg, self.s)
        host.assert_called_once_with(self.cfg, self.s, self.sha)
        self.assertEqual(self.s['stage'], 'passed')

    def test_ci_test_failure_uses_failed_steps_and_exact_reviewed_commit(self):
        self.s['reviewed_sha'] = self.sha
        check = {'conclusion': 'FAILURE', 'detailsUrl': 'https://github.com/a/b/actions/runs/12/job/34'}
        job = {'id': 34, 'run_id': 12, 'head_sha': self.sha, 'status': 'completed',
               'conclusion': 'failure', 'steps': [{'name': 'Test', 'conclusion': 'failure'}]}
        output = 'Test\t00:01 +0 -1: game_feedback_test.dart [E]\nExpected: 1\nActual: 2\nSome tests failed.'
        with patch.object(rev, 'pr_check_rollup', return_value=[check, check]), \
             patch.object(rev, 'gh_json', return_value=job), \
             patch.object(core, 'run_command', return_value=output) as cli:
            failures = rev.ci_test_failures(self.cfg, 'a/b', self.s, self.info)
            cli.assert_called_once_with(
                ['gh', 'run', 'view', '--repo', 'github.com/a/b', '--job', '34', '--log-failed'],
                cwd=self.cfg.repo, timeout=90,
            )
        self.assertEqual([(f['job_id'], f['log']) for f in failures], [('34', output)])

        for label, bad_job, bad_output in [
            ('stale revision', {**job, 'head_sha': self.other_sha}, output),
            ('build failed', {**job, 'steps': [{'name': 'Build Android', 'conclusion': 'failure'}]}, output),
            ('infrastructure', job, 'flutter: command not found\nSome tests failed.'),
            ('no assertion', job, 'Process completed with exit code 1.'),
        ]:
            with self.subTest(label=label), \
                 patch.object(rev, 'pr_check_rollup', return_value=[check]), \
                 patch.object(rev, 'gh_json', return_value=bad_job), \
                 patch.object(core, 'run_command', return_value=bad_output):
                self.assertEqual(rev.ci_test_failures(self.cfg, 'a/b', self.s, self.info), [])

        merge = {**self.info, 'merge_commit_sha': self.other_sha}
        merge_job = {**job, 'head_sha': self.other_sha}
        for run_head in [self.sha, 'c' * 40]:
            run = {'pull_requests': [{'number': 12, 'head': {'sha': run_head}}]}
            with self.subTest(run_head=run_head), \
                 patch.object(rev, 'pr_check_rollup', return_value=[check]), \
                 patch.object(rev, 'gh_json', side_effect=[merge_job, run]), \
                 patch.object(core, 'run_command', return_value=output) as cli:
                failures = rev.ci_test_failures(self.cfg, 'a/b', self.s, merge)
            if run_head == self.sha:
                self.assertEqual(len(failures), 1)
                cli.assert_called_once()
            else:
                self.assertEqual(failures, [])
                cli.assert_not_called()

    def test_ci_repair_budget_is_separate_and_patch_returns_to_review(self):
        self.s.update(stage='ci', reviewed_sha=self.sha, review_rounds=3, fix_rounds=2,
                      result={'verdict': 'pass', 'findings': []})
        checkout = self.root / 'fix'
        checkout.mkdir()
        evidence = [{'failed_steps': ['Test'], 'job_id': '34', 'log': 'Some tests failed.'}]
        operations = []
        def git(args, **kwargs):
            if 'rev-parse' in args:
                return self.other_sha
            if 'diff' in args:
                return 'test/game_test.dart'
            if 'commit' in args:
                operations.append('commit')
            if 'push' in args:
                operations.append('push')
                self.info['head']['sha'] = self.other_sha
            return ''
        def agent(cfg, state, path, prompt, role, output):
            self.assertEqual(role, 'fix')
            diagnostics = Path(state['ci_test_failure_path'])
            self.assertIn(str(diagnostics), prompt)
            self.assertEqual(json.loads(diagnostics.read_text())['failed_jobs'], evidence)
            self.assertEqual(diagnostics.stat().st_mode & 0o777, 0o600)
            operations.append('agent')
            output.write_text('Repaired')
            state['fix_completed'] = True
        def verify(*args):
            operations.append('verify')
            return 0, 'All tests passed', self.root / 'verify.log'
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'current_controller_blockers', return_value=[]), \
             patch.object(rev, 'pr_checks', return_value='failed'), \
             patch.object(rev, 'ci_test_failures', return_value=evidence) as collect, \
             patch.object(rev, 'agent_run', side_effect=agent), \
             patch.object(rev, 'begin_worktree', return_value=checkout), \
             patch.object(rev, 'check_fix_worktree'), \
             patch.object(rev, 'current_task_context', return_value={}), \
             patch.object(rev, 'verify_fix', side_effect=verify), \
             patch.object(rev, 'forget_worktree'), \
             patch.object(core, 'run_command', side_effect=git):
            rev.perform(self.cfg, self.s)
            self.assertEqual(self.s['stage'], 'ci_test_repair')
            self.assertEqual(operations, [])
            rev.perform(self.cfg, self.s)
            self.assertEqual(self.s['stage'], 'review')
            self.assertEqual(operations, ['agent', 'verify', 'commit', 'push'])
            self.assertEqual(self.s['fix_rounds'], 2)
            self.assertEqual(self.s['ci_test_repairs'], 1)
            self.assertIsNone(self.s['reviewed_sha'])
            self.s.update(stage='ci', reviewed_sha=self.other_sha, review_rounds=4,
                          result={'verdict': 'pass', 'findings': []})
            rev.perform(self.cfg, self.s)
            self.assertEqual(self.s['stage'], 'manual')
            self.assertIn('budget exhausted', self.s['error'])
            collect.assert_called_once()

    def test_passed_checkpoint_is_invalidated_if_new_commit_is_pushed(self):
        self.s.update(stage='passed', reviewed_sha=self.sha,review_rounds=2,
                      result={'verdict':'pass'}, review_completed=True)
        self.info['head']['sha'] = self.other_sha
        with patch.object(rev,'repository_name',return_value='a/b'), \
             patch.object(rev,'pr_info',return_value=self.info):
            call = self.run_mocked(perform=lambda cfg,state,**kw: rev.stage_to(cfg,state,'passed'))
        self.assertEqual(call.call_count,1)
        self.assertEqual(self.s['review_rounds'],2)
        self.assertIsNone(self.s['reviewed_sha'])
        self.assertIsNone(self.s['result'])

    def test_stops_when_manual_intervention_is_already_required(self):
        self.s.update(stage='manual', error='Automatic review fix budget exhausted',fix_rounds=2)
        with self.assertRaisesRegex(core.WorkerError,'engineering stop'):
            self.run_mocked(perform=lambda *a,**kw: self.fail('must not start Agent A or B'))
        self.assertEqual(self.s['stage'],'manual')
        self.assertEqual(self.s['fix_rounds'],2)

    def test_stops_when_budget_is_exhausted_during_review(self):
        self.s.update(stage='publish', reviewed_sha=self.sha,fix_rounds=2,
                      result={'verdict':'changes_requested','summary':'issue remains','findings':[
                          {'id':'F1','severity':'high','path':'lib/game.dart','line':1,'body':'Unresolved blocker'}]})
        with patch.object(rev,'repository_name',return_value='a/b'), \
             patch.object(rev,'pr_info',return_value=self.info), \
             patch.object(rev,'publish_review'), \
             patch.object(rev,'agent_run') as agent:
            with self.assertRaisesRegex(core.WorkerError,'budget exhausted'):
                self.run_mocked(perform=rev.perform)
        agent.assert_not_called()
        self.assertEqual(self.s['stage'],'manual')
        self.assertEqual(self.s['fix_rounds'],2)

    def test_failed_verification_repairs_before_any_push_in_auto_advance(self):
        """Regression: failing verification must NOT accidentally stage fix_commit."""
        self.s.update(stage='fix_verify',reviewed_sha=self.sha,fix_rounds=1,
                      fix_session='existing-thread')
        fix_dir = rev.review_dir(self.cfg) / 'worktrees' / 'SSG-8-fix'
        fix_dir.mkdir(parents=True)
        calls=[]
        def git(argv,**kw):
            calls.append(argv)
            if 'rev-parse' in argv: return self.other_sha
            if 'diff' in argv: return 'lib/physics.dart'
            return ''
        def verify(cfg,state,path):
            number = sum(1 for c in calls if c == 'verified')
            calls.append('verified')
            if number == 0:
                return (1,'Some tests failed: static collision Actual: -1.0',self.root/'verify.log')
            return (0,'All tests passed',self.root/'verify.log')
        def agent(cfg,state,path,prompt,role,out,schema=None):
            self.assertEqual(state['fix_session'],'existing-thread')
            context = Path(re.search(r"current controller context at '([^']+)'", prompt)[1])
            self.assertIn('Some tests failed', json.loads(context.read_text())['verification_failure'])
            calls.append('agent-repair')
            out.write_text('Repaired')
            state['fix_completed']=True
        with patch.object(rev,'repository_name',return_value='a/b'), \
             patch.object(rev,'pr_info',return_value=self.info), \
             patch.object(rev,'verify_fix',side_effect=verify), \
             patch.object(rev,'agent_run',side_effect=agent), \
             patch.object(core,'run_command',side_effect=git), \
             patch.object(rev, 'check_fix_worktree'), \
             patch.object(rev, 'current_task_context', return_value={}):
            rev.perform(self.cfg,self.s,auto_advance=True)
        self.assertEqual(self.s['stage'],'recheck')
        self.assertEqual(self.s['test_repair_attempts'],1)
        self.assertLess(calls.index('agent-repair'),next(i for i,c in enumerate(calls) if isinstance(c,list) and 'commit' in c))
        self.assertEqual(len([c for c in calls if isinstance(c,list) and 'push' in c]),1)

    def test_head_polling_stops_at_configured_limit_without_resetting_checkpoint(self):
        self.s.update(stage='recheck',error='Waiting for GitHub PR head to reflect the pushed fix',
                      next_retry_at=(core.utcnow() + timedelta(hours=1)).isoformat())
        class Clock:
            now = 0.0
            def monotonic(self): return self.now
            def sleep(self, seconds): self.now += seconds
        clock = Clock()
        real_config = rev.config
        def cfg():
            settings = real_config()
            settings.update(head_wait_seconds=3,head_poll_seconds=1)
            return settings
        with patch.object(rev,'config',side_effect=cfg), \
             patch.object(rev.time,'monotonic',side_effect=clock.monotonic), \
             patch.object(rev.time,'sleep',side_effect=clock.sleep):
            call = self.run_mocked(perform=lambda cfg,state,**kw: None)
        self.assertGreaterEqual(call.call_count,2)
        self.assertLessEqual(call.call_count,4)
        self.assertGreaterEqual(clock.now,3)
        self.assertEqual(self.s['stage'],'recheck')
        self.assertEqual(self.s['fix_rounds'],0)

    def test_each_external_wait_gets_a_fresh_window_after_review_and_repair(self):
        class Clock:
            now = 0.0
            def monotonic(self): return self.now
            def sleep(self, seconds): self.now += seconds

        real_config = rev.config
        settings = {**real_config(), 'head_wait_seconds': 3, 'head_poll_seconds': 1,
                    'ci_wait_seconds': 3, 'ci_poll_seconds': 1}
        cases = [('recheck', 'pr_head_pending', 'recheck', 'pr_head_pending'),
                 ('integrate_recheck', 'integration_head_pending', 'recheck', 'pr_head_pending'),
                 ('ci', 'ci_pending', 'ci', 'ci_pending')]
        for first_stage, first_code, next_stage, next_code in cases:
            with self.subTest(first=first_code, following=next_code):
                clock = Clock()
                poll_times = []
                state = rev.create_state(self.cfg, self.job)
                state['stage'] = first_stage

                def process(cfg, current, **kwargs):
                    poll_times.append(clock.now)
                    if len(poll_times) == 2:
                        # One auto-advance call can finish the old wait, run
                        # review and repairs, push, and reach another wait.
                        rev.stage_to(cfg, current, 'review')
                        clock.now += 10
                        rev.stage_to(cfg, current, next_stage)
                    code = next_code if len(poll_times) >= 2 else first_code
                    rev.wait_for(cfg, current, 'Waiting', code=code)

                with patch.object(rev, 'config', return_value=settings), \
                     patch.object(rev.time, 'monotonic', side_effect=clock.monotonic), \
                     patch.object(rev.time, 'sleep', side_effect=clock.sleep), \
                     patch.object(rev, 'perform', side_effect=process), \
                     redirect_stdout(StringIO()) as output:
                    rev.wait_for(self.cfg, state, 'Waiting', code=first_code)
                    rev._drive_review_state(self.cfg, state, minutes=1)

                self.assertEqual(poll_times[:3], [0, 1, 11])
                self.assertEqual(clock.now, 14)
                self.assertEqual(state['stage'], next_stage)
                self.assertEqual(state['stop_reason'], next_code)
                self.assertIn('still pending after 3s', output.getvalue())

    def test_new_head_restarts_review_without_replenishing_exhausted_fix_budget(self):
        self.budget_stopped_state()
        with self.assertRaisesRegex(core.WorkerError, 'budget exhausted'):
            self.run_mocked(perform=lambda *a, **kw: self.fail('same head must stay stopped'))
        self.info['head']['sha'] = self.other_sha
        def updated(cfg, state, **kwargs):
            self.assertEqual(state['stage'], 'review')
            self.assertEqual(state['fix_rounds'], 2)
            self.assertEqual(state['review_rounds'], 3)
            self.assertIsNone(state['result'])
            rev.stage_to(cfg, state, 'passed')
        self.assertEqual(self.run_mocked(perform=updated).call_count, 1)

    def budget_stopped_state(self):
        self.s.update(stage='manual', error='Automatic review fix budget exhausted',
                      failure_kind='manual', reviewed_sha=self.sha, fix_rounds=2,
                      review_rounds=3, result={
                          'verdict': 'changes_requested', 'summary': 'Fix collision response',
                          'findings': [{'id': '1', 'severity': 'high', 'path': 'lib/collision.dart',
                                        'line': 11, 'body': 'Incorrect normal'}]})
        rev.persist(self.cfg, self.s)

    def test_config_increase_resumes_existing_review_without_resetting_counts(self):
        self.budget_stopped_state()
        seen = []
        def finish(cfg, state, **kwargs):
            seen.append((state['stage'], state['fix_rounds'], state['review_rounds'],
                         state['reviewed_sha'], state['result']['summary']))
            rev.stage_to(cfg, state, 'passed')
        with patch.dict(os.environ, {'MAX_AUTO_REVIEW_FIXES': '4'}):
            called = self.run_mocked(perform=finish)
        self.assertEqual(called.call_count, 1)
        self.assertEqual(seen, [('fix_prepare', 2, 3, self.sha, 'Fix collision response')])
        saved = rev.load_state(self.cfg, 'SSG-8')
        self.assertEqual(saved['stage'], 'passed')
        self.assertEqual(saved['fix_rounds'], 2)
        self.assertEqual(saved['review_rounds'], 3)

    def test_config_increase_dry_run_does_not_change_manual_checkpoint(self):
        self.budget_stopped_state()
        output = StringIO()
        with patch.dict(os.environ, {'MAX_AUTO_REVIEW_FIXES': '3'}), \
             patch.object(core, 'single_worker_lock', return_value=nullcontext()), \
             patch.object(core, 'all_jobs', return_value=[self.job]), \
             patch.object(core, 'Jira') as Jira, \
             patch.object(rev, 'perform') as perform, \
             patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             redirect_stdout(output):
            Jira.return_value.issue.return_value = {'fields': {'status': {'name': 'In Review'}}}
            rev.review_run(self.cfg, issue_key='SSG-8', dry_run=True)
        self.assertIn('fixes used=2, new limit=3', output.getvalue())
        perform.assert_not_called()
        self.assertEqual(rev.load_state(self.cfg, 'SSG-8')['stage'], 'manual')

    def test_config_increase_resumes_using_legacy_review_once(self):
        self.budget_stopped_state()
        class Jira:
            def __init__(self, cfg): pass
            def issue(self, key): return {'fields': {'status': {'name': 'In Review'}}}
        seen = []
        with patch.dict(os.environ, {'MAX_AUTO_REVIEW_FIXES': '3'}), \
             patch.object(core, 'single_worker_lock', return_value=nullcontext()), \
             patch.object(core, 'all_jobs', return_value=[self.job]), \
             patch.object(core, 'Jira', Jira), \
             patch.object(rev, 'list_open_prs', return_value=[self.s['pr_number']]), \
             patch.object(rev, 'perform', side_effect=lambda cfg, state: seen.append(state['stage'])):
            rev.review_once(self.cfg)
        self.assertEqual(seen, ['fix_prepare'])
        self.assertEqual(rev.load_state(self.cfg, 'SSG-8')['stage'], 'fix_prepare')

    def test_config_increase_does_not_resume_other_manual_errors(self):
        self.budget_stopped_state()
        self.s['error'] = 'GitHub CI checks failed; inspect PR'
        rev.persist(self.cfg, self.s)
        with patch.dict(os.environ, {'MAX_AUTO_REVIEW_FIXES': '9'}):
            with self.assertRaisesRegex(core.WorkerError, 'engineering stop'):
                self.run_mocked(perform=lambda *args, **kw: self.fail('must not start'))
        self.assertEqual(rev.load_state(self.cfg, 'SSG-8')['stage'], 'manual')

    def test_config_increase_requires_original_review_evidence(self):
        self.budget_stopped_state()
        with patch.dict(os.environ, {'MAX_AUTO_REVIEW_FIXES': '4'}):
            self.s['result'] = None
            self.assertFalse(rev.can_resume_with_raised_fix_budget(self.s, rev.config()['max_fixes']))
            self.s['result'] = {'verdict': 'pass'}
            self.assertFalse(rev.can_resume_with_raised_fix_budget(self.s, rev.config()['max_fixes']))
            self.s['result'] = {'verdict': 'changes_requested'}
            self.s['reviewed_sha'] = None
            self.assertFalse(rev.can_resume_with_raised_fix_budget(self.s, rev.config()['max_fixes']))

    def test_other_manual_errors_keep_their_original_stop(self):
        self.s.update(stage='manual', error='Worktree contains conflicts', reviewed_sha=self.sha)
        with self.assertRaisesRegex(core.WorkerError, 'Worktree contains conflicts'):
            self.run_mocked(perform=lambda *a, **kw: self.fail('keep unsafe worktree stopped'))


if __name__=='__main__':
    unittest.main()
