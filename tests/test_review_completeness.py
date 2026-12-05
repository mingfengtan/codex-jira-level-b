"""Offline regression tests for complete review handoff and review history."""
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

import orchestrator as core
import review_worker as rev
from test_review_loop import MockCfg


def finding(i, severity='high', body=None):
    return {'id': f'F{i}', 'severity': severity, 'path': 'lib/game.dart',
            'line': i + 1, 'body': body or f'Actionable finding {i}'}


def result(findings, prior=None, gaps=None, verdict=None):
    return {'verdict': verdict or ('changes_requested' if any(f['severity'] in rev.BLOCKING for f in findings) else 'pass'),
            'summary': 'Review', 'findings': findings, 'prior_dispositions': prior or [],
            'coverage_gaps': gaps or []}


class CompletenessTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cfg = MockCfg(self.root)
        self.sha = 'a' * 40
        self.next_sha = 'b' * 40
        self.info = {'number': 12, 'state': 'open', 'merged_at': None,
                     'head': {'sha': self.sha, 'ref': 'codex/SSG-4', 'repo': {'full_name': 'a/b'}},
                     'base': {'ref': 'main'}, 'changed_files': 1}
        self.s = rev.create_state(self.cfg, {'key': 'SSG-4', 'branch': 'codex/SSG-4',
                                      'pr_url': 'https://github.com/a/b/pull/12'})
        self.logs = rev.review_dir(self.cfg) / 'logs'
        self.logs.mkdir()
        self.checkout = self.root / 'checkout'
        self.checkout.mkdir()
        env = patch.dict(os.environ, {'AUTO_PR_INTEGRATION': 'false', 'MAX_AUTO_REVIEW_FIXES': '4',
                                      'REVIEW_REQUIRE_CI': 'true'})
        env.start()
        self.addCleanup(env.stop)

    def review_file(self, value, **kwargs):
        file = self.logs / 'test-review.json'
        file.write_text(json.dumps(value))
        return rev.load_result(file, **kwargs)

    def test_strict_contracts_have_no_finding_count_limit(self):
        def visit(schema):
            self.assertNotIn('maxItems', schema)
            if schema.get('type') == 'object':
                self.assertEqual(set(schema['required']), set(schema['properties']))
                self.assertFalse(schema['additionalProperties'])
            for sub in schema.get('properties', {}).values():
                visit(sub)
            if 'items' in schema:
                visit(schema['items'])
        visit(rev.REVIEW_SCHEMA_V2)
        visit(rev.REVIEW_SCHEMA_V5)
        visit(rev.REVIEW_SCHEMA_V6)
        visit(rev.REVIEW_SCHEMA_V7)
        visit(rev.FIX_REPORT_SCHEMA)
        visit(rev.FIX_REPORT_SCHEMA_V2)
        self.assertEqual(len(self.review_file(result([finding(i) for i in range(31)]), require_extended=True)['findings']), 31)

    def test_legacy_review_result_is_readable(self):
        old = {'verdict': 'pass', 'summary': 'Old checkpoint', 'findings': []}
        self.assertEqual(self.review_file(old), old)
        with self.assertRaisesRegex(core.WorkerError, 'Invalid or incomplete'):
            self.review_file(old, require_extended=True)

    def test_behavioral_checks_require_each_area_and_concrete_accounting(self):
        value = result([])
        value.update(file_coverage=[{'paths': ['lib/game.dart'], 'evidence': 'Traced state lifecycle'}],
                     behavioral_checks=[
                         {'area': area, 'paths': ['lib/game.dart'], 'scenarios': ['Dispose during startup'],
                          'evidence': 'Checked production caller and cancellation regression.'}
                         for area in rev.REVIEW_AREAS])
        self.review_file(value, expected_files={'lib/game.dart'}, require_v6=True)
        cases = [
            value['behavioral_checks'][:-1],
            value['behavioral_checks'][:-1] + [value['behavioral_checks'][0]],
            [{**check, 'scenarios': []} for check in value['behavioral_checks']],
            [{**check, 'evidence': ''} for check in value['behavioral_checks']],
        ]
        for checks in cases:
            with self.subTest(checks=checks), self.assertRaisesRegex(core.WorkerError, 'Behavioral review'):
                self.review_file({**value, 'behavioral_checks': checks},
                                 expected_files={'lib/game.dart'}, require_v6=True)

    def test_exact_duplicate_findings_keep_strongest_severity(self):
        original = finding(1, 'low')
        duplicate = {**original, 'id': 'stronger', 'severity': 'high'}
        other = {**original, 'id': 'different', 'body': 'Different defect', 'severity': 'medium'}
        got = self.review_file(result([original, duplicate, other]))
        self.assertEqual([f['id'] for f in got['findings']], ['stronger', 'different'])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaisesRegex(core.WorkerError, 'unique'):
            self.review_file(result([finding(1), {**finding(2), 'id': 'F1'}]))

    def test_low_only_pass_does_not_invoke_fixer(self):
        self.s.update(stage='publish', reviewed_sha=self.sha, result=result([finding(1, 'low')]))
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'publish_review'), patch.object(rev, 'pr_checks', return_value='passed'), \
             patch.object(rev, 'forget_worktree'), patch.object(core, 'Jira'), \
             patch.object(rev, 'current_controller_blockers', return_value=[]), \
             patch.object(rev, 'delivery_host_verification', return_value={'outcome':'pass'}), \
             patch.object(rev, 'agent_run') as agent:
            rev.perform(self.cfg, self.s, auto_advance=True)
        self.assertEqual(self.s['stage'], 'passed')
        self.assertEqual(self.s['fix_rounds'], 0)
        agent.assert_not_called()

    def test_inconsistent_verdict_and_material_coverage_gap_fail_closed(self):
        for value in (result([finding(1)], verdict='pass'),
                      result([finding(1, 'low')], verdict='changes_requested'),
                      result([], gaps=['Could not inspect changed file'])):
            with self.subTest(value=value), self.assertRaises(core.WorkerError) as exc:
                self.review_file(value)
            self.assertEqual(exc.exception.kind, 'manual')
        clean_review = {**result([]), 'summary': 'Controller host verification and post-pre-pass CI are pending.'}
        self.assertEqual(rev.engineering_verdict(self.review_file(clean_review)), 'pass')

    def test_large_batch_handoff_uses_full_file_and_paginated_comments(self):
        # Over 70k chars and more than 10 findings; each is unique.
        findings = [finding(i, body=f'Issue {i}: ' + 'x' * 4000) for i in range(20)]
        findings.append(finding(99, 'low'))
        earlier = finding(30)
        self.s.update(reviewed_sha=self.next_sha, review_rounds=1, result=result([earlier]))
        rev.archive_review(self.s)
        self.s.update(stage='fix', reviewed_sha=self.sha, review_rounds=2, fix_rounds=1,
                      result=result(findings))
        inline = {'commit_id': self.sha, 'path': findings[0]['path'], 'line': findings[0]['line'],
                  'body': '[HIGH] ' + findings[0]['body']}
        page1 = [inline] + [{'commit_id': 'old', 'path': 'old', 'line': i, 'body': str(i)} for i in range(99)]
        carried_comment = {'commit_id': self.sha, 'original_commit_id': self.next_sha, 'path': earlier['path'],
                           'line': 2, 'body': '[HIGH] ' + earlier['body']}
        page2 = [inline, carried_comment, {'commit_id': self.sha, 'original_commit_id': self.next_sha,
                                           'path': earlier['path'], 'line': 2, 'body': 'Additional observation'}]
        captured = {}
        def agent(cfg, state, path, prompt, role, output, schema=None):
            self.assertEqual(role, 'fix')
            self.assertTrue(schema)
            self.assertLess(len(prompt), 10000)
            batch_path = Path(state['fix_batch_path'])
            self.assertIn(str(batch_path), prompt)
            captured.update(json.loads(batch_path.read_text()))
            output.write_text(json.dumps({'summary': 'Batch repaired', 'dispositions': [
                {'id': f['id'], 'status': 'fixed', 'evidence': 'Regression test'} for f in captured['blocking_findings']]}))
            state['fix_completed'] = True
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'begin_worktree', return_value=self.checkout), \
             patch.object(rev, 'check_fix_worktree'), \
             patch.object(rev, 'current_task_context', return_value={}), \
             patch.object(rev, 'gh_json', side_effect=[page1, page2]) as gh, \
             patch.object(rev, 'agent_run', side_effect=agent) as called, \
             patch.object(rev, 'verify_fix', return_value=(1, 'Some tests failed', self.logs/'verify.log')):
            rev.perform(self.cfg, self.s)
        self.assertEqual(self.s['stage'], 'fix_test_repair')
        called.assert_called_once()
        self.assertEqual(captured['blocking_findings'], findings[:-1])
        self.assertEqual(captured['advisory_findings'], findings[-1:])
        self.assertEqual([c['body'] for c in captured['additional_inline_observations']], ['Additional observation'])
        self.assertIn('page=2', gh.call_args_list[1].args[-1])
        self.assertGreater(Path(self.s['fix_batch_path']).stat().st_size, 24000)
        self.assertEqual(Path(self.s['fix_batch_path']).stat().st_mode & 0o777, 0o600)
        saved = rev.load_state(self.cfg, self.s['key'])
        self.assertEqual(saved['review_history'][0]['result']['findings'], [earlier])
        self.assertEqual(saved['review_history'][-1]['handoff']['blocking_findings'], 20)
        self.assertEqual(len(saved['review_history'][-1]['fix_report']['dispositions']), 20)

    def test_paginated_comments_fail_explicitly_on_repeated_page(self):
        page = [{'id': i} for i in range(100)]
        with patch.object(rev, 'gh_json', side_effect=[page, page]), \
             self.assertRaisesRegex(core.WorkerError, 'repeated a page'):
            list(rev.gh_pages(self.cfg, 'repos/a/b/pulls/12/comments'))

    def test_oversized_review_publication_preserves_every_character_and_resumes(self):
        findings = [finding(i, body=f'UNIQUE-{i}-' + '\u2603' * 3000) for i in range(20)]
        self.s.update(reviewed_sha=self.sha, result=result(findings))
        posted = {}
        def post(args, **kwargs):
            body = json.loads(Path(args[args.index('--input')+1]).read_text())['body']
            marker = re.search(r'<!-- (.*?) -->', body).group(1)
            self.assertNotIn(marker, posted)
            self.assertLess(len(body.encode('utf-8')), 48000)
            posted[marker] = body
            return '{}'
        with patch.object(rev, 'existing_review', return_value=False), \
             patch.object(rev, 'existing_pr_comment', side_effect=lambda c,r,n,m: m in posted), \
             patch.object(rev, 'files_for_inline', return_value={}), \
             patch.object(core, 'run_command', side_effect=post):
            rev.publish_review(self.cfg, self.s, 'a/b', self.info)
            count = len(posted)
            rev.publish_review(self.cfg, self.s, 'a/b', self.info)
        self.assertGreater(count, 1)
        self.assertEqual(len(posted), count)
        full = ''.join(b.split('\n\n', 1)[1] for b in posted.values())
        for f in findings:
            self.assertIn(f['body'], full)

    def test_fix_report_requires_every_blocker(self):
        path = self.logs/'report.json'
        review = result([finding(1), finding(2), finding(3, 'low')])
        path.write_text(json.dumps({'summary': 'Fix', 'dispositions': [{'id': 'F1', 'status': 'fixed', 'evidence': 'Test'}]}))
        with self.assertRaisesRegex(core.WorkerError, 'every blocking'):
            rev.load_fix_report(path, review)
        path.write_text(json.dumps({'summary': 'Fix', 'dispositions': [
            {'id': 'F1', 'status': 'fixed', 'evidence': 'Test'}, {'id': 'F2', 'status': 'disputed', 'evidence': 'Counterexample'}]}))
        self.assertEqual(len(rev.load_fix_report(path, review)['dispositions']), 2)

    def test_commit_message_uses_latest_repair_summary_and_preserves_evidence(self):
        self.s.update(fix_rounds=3, fix_contract_version=2, test_repair_attempts=1)
        (self.logs / 'SSG-4.fix-report.3.json').write_text(json.dumps({
            'summary': 'Initial repair', 'dispositions': []}))
        latest = {'summary': 'Repair focus teardown',
                  'commit_title': 'SSG-4: Release retired audio focus before route replacement',
                  'commit_body': 'Serialize cleanup before a new route starts.\n\nTests: focused lifecycle suite passed.',
                  'dispositions': [{'id': 'F1', 'status': 'fixed', 'evidence': 'Delayed teardown regression.'}]}
        path = self.logs / 'SSG-4.fix-report.3.repair.1.json'
        path.write_text(json.dumps(latest))
        self.assertEqual(rev.load_fix_report(path, result([finding(1)])), latest)
        title, body = rev.fix_commit_message(self.s, self.logs, 'lib/audio.dart')
        self.assertEqual(title, 'SSG-4: Release retired audio focus before route replacement')
        self.assertIn('Tests: focused lifecycle suite passed.', body)
        self.assertIn('F1 (fixed): Delayed teardown regression.', body)

    def test_blocked_repair_stops_before_verification(self):
        self.s.update(stage='fix', reviewed_sha=self.sha, result=result([finding(1)]),
                      review_rounds=1, fix_rounds=1)
        def agent(cfg, state, path, prompt, role, output, schema=None):
            output.write_text(json.dumps({'summary':'Blocked','dispositions':[{'id':'F1','status':'blocked','evidence':'Missing prerequisite'}]}))
            state['fix_completed'] = True
        with patch.object(rev, 'repository_name', return_value='a/b'), \
             patch.object(rev, 'pr_info', return_value=self.info), \
             patch.object(rev, 'begin_worktree', return_value=self.checkout), \
             patch.object(rev, 'check_fix_worktree'), \
             patch.object(rev, 'current_task_context', return_value={}), \
             patch.object(rev, 'gh_json', return_value=[]), \
             patch.object(rev, 'agent_run', side_effect=agent), \
             patch.object(rev, 'verify_fix') as verify:
            rev.perform(self.cfg, self.s)
        self.assertEqual(self.s['stage'], 'manual')
        self.assertIn('blocked findings', self.s['error'])
        verify.assert_not_called()

    def test_new_head_archives_old_review_and_checks_each_previous_blocker(self):
        prior = result([finding(1), finding(2)])
        self.s.update(stage='passed', reviewed_sha=self.sha, review_running_sha=self.sha, result=prior, review_rounds=1)
        self.assertTrue(rev.reset_for_new_head(self.cfg, self.s, self.next_sha))
        self.assertIsNone(self.s['result'])
        self.assertEqual(self.s['review_history'][0]['result'], prior)
        old = rev.previous_review(self.s, self.next_sha)
        with self.assertRaisesRegex(core.WorkerError, 'every previous'):
            self.review_file(result([]), previous=old, require_extended=True)
        dispositions = [{'ref': 'P1', 'status': 'fixed', 'current_finding_id': '', 'evidence': 'Regression passed'},
                        {'ref': 'P2', 'status': 'still_open', 'current_finding_id': 'F8', 'evidence': 'Same path still fails'}]
        got = self.review_file(result([finding(8), finding(9)], prior=dispositions), previous=old, require_extended=True)
        metrics = rev.review_metrics(got, old)
        self.assertEqual(metrics['previous_blockers_verified_fixed'], 1)
        self.assertEqual(metrics['new_findings'], 1)
        with self.assertRaisesRegex(core.WorkerError, 'Unresolved or unverified'):
            self.review_file(result([], prior=dispositions), previous=old, require_extended=True)

    def test_independent_review_can_dismiss_a_prior_finding_with_evidence(self):
        previous = {'round': 1, 'sha': self.sha, 'result': result([finding(1)])}
        dismissal = {'ref': 'P1', 'status': 'dismissed', 'current_finding_id': '',
                     'evidence': 'The ticket changes feedback. The suggested renderer cleanup predates this PR, '
                                 'and the launch, impact and pause acceptance paths use the existing resolver unchanged.'}
        report = {**result([], prior=[dismissal]),
                  'file_coverage': [{'paths': ['lib/game.dart'], 'evidence': 'Inspected feedback subscription and caller.'}],
                  'behavioral_checks': [{'area': area, 'paths': ['lib/game.dart'],
                                         'scenarios': ['Pause after a feedback event'],
                                         'evidence': 'Traced production subscription and focused regression.'}
                                        for area in rev.REVIEW_AREAS]}
        loaded = self.review_file(report, previous=previous, expected_files={'lib/game.dart'}, require_v7=True)
        self.assertEqual(rev.engineering_verdict(loaded), 'pass')
        self.assertEqual(rev.review_metrics(loaded, previous)['previous_blockers_dismissed'], 1)
        with self.assertRaisesRegex(core.WorkerError, 'Invalid or incomplete'):
            self.review_file(report, previous=previous, expected_files={'lib/game.dart'}, require_v6=True)
        for invalid in ({**dismissal, 'evidence': ' '}, {**dismissal, 'current_finding_id': 'F1'}):
            with self.subTest(disposition=invalid), self.assertRaises(core.WorkerError):
                self.review_file({**report, 'prior_dispositions': [invalid]}, previous=previous,
                                 expected_files={'lib/game.dart'}, require_v7=True)
        with self.assertRaisesRegex(core.WorkerError, 'every previous'):
            self.review_file({**report, 'prior_dispositions': []}, previous=previous,
                             expected_files={'lib/game.dart'}, require_v7=True)
        real_blocker = {**finding(2), 'category': 'code_fix'}
        with self.assertRaisesRegex(core.WorkerError, 'pass despite blocking'):
            self.review_file({**report, 'findings': [real_blocker]}, previous=previous,
                             expected_files={'lib/game.dart'}, require_v7=True)

    def test_disputed_findings_return_to_independent_review_only_with_clean_worktree(self):
        for changes in ('', ' M lib/game.dart\n'):
            with self.subTest(changes=changes):
                state = rev.create_state(self.cfg, {'key': 'SSG-4', 'branch': 'codex/SSG-4',
                                                   'pr_url': self.s['pr_url']})
                state.update(stage='fix', reviewed_sha=self.sha, review_rounds=1, fix_rounds=1,
                             review_session='previous-review-thread', fix_contract_version=2,
                             result=result([finding(1)]))

                def agent(cfg, current, path, prompt, role, output, schema=None):
                    self.assertEqual(role, 'fix')
                    output.write_text(json.dumps({'summary': 'The finding is outside the ticket scope.',
                                                   'dispositions': [{'id': 'F1', 'status': 'disputed',
                                                                     'evidence': 'The renderer cleanup predates the PR '
                                                                                 'and leaves feedback behavior intact.'}]}))
                    current['fix_completed'] = True

                with patch.object(rev, 'repository_name', return_value='a/b'), \
                     patch.object(rev, 'pr_info', return_value=self.info), \
                     patch.object(rev, 'begin_worktree', return_value=self.checkout), \
                     patch.object(rev, 'check_fix_worktree'), \
                     patch.object(rev, 'current_task_context', return_value={}), \
                     patch.object(rev, 'gh_pages', return_value=[]), \
                     patch.object(rev, 'agent_run', side_effect=agent), \
                     patch.object(core, 'run_command', return_value=changes) as git, \
                     patch.object(rev, 'verify_fix', return_value=(1, 'Some tests failed', self.logs / 'verify.log')) as verify:
                    rev.perform(self.cfg, state)
                if changes:
                    verify.assert_called_once()
                    self.assertEqual(state['stage'], 'fix_test_repair')
                else:
                    verify.assert_not_called()
                    self.assertEqual(state['stage'], 'review')
                    self.assertIsNone(state['review_session'])
                    self.assertFalse(state['review_completed'])
                    self.assertEqual(state['review_contract_version'], rev.REVIEW_CONTRACT_VERSION)
                    previous = rev.previous_review(state, self.sha)
                    self.assertEqual(previous['sha'], self.sha)
                    self.assertEqual(previous['fix_report']['dispositions'][0]['status'], 'disputed')
                    git.assert_called_once_with(['git', 'status', '--porcelain'], cwd=self.checkout)
                    self.assertEqual(state['fix_rounds'], 1)
                    self.assertIsNone(state.get('prepass_ci'))

    def test_review_context_contains_jira_criteria_and_does_not_repeat_findings(self):
        self.cfg.token = 'test-token-not-for-agent'
        older = finding(2, body='Relevant older blocking evidence')
        self.s.update(reviewed_sha='c' * 40, result=result([older]), review_rounds=1)
        rev.archive_review(self.s)
        prior = {**result([finding(1)]), 'file_coverage': [{'paths': ['lib/game.dart'], 'evidence': 'Prior coverage evidence'}]}
        self.s.update(reviewed_sha=self.sha, result=prior, review_rounds=2)
        rev.archive_review(self.s)
        rev.persist(self.cfg, self.s)
        newer = {**self.info, 'head': {**self.info['head'], 'sha': self.next_sha}}
        with patch.dict(os.environ, {'REVIEW_CI_WORKFLOW': 'flutter_quality.yml'}), \
             patch.object(core, 'Jira') as jira:
            jira.return_value.issue.return_value = {'key':'SSG-4', 'fields': {'summary': 'Ticket', 'description': 'Required behavior'}}
            jira.return_value.requirement_comments.return_value = []
            path = rev.prepare_review_context(self.cfg, self.s, newer, self.logs)
        data = json.loads(path.read_text())
        self.assertEqual(data['jira_issue']['description'], 'Required behavior')
        self.assertEqual(data['controller_verification'], {'host_check_command': self.cfg.check_command,
                                                          'ci_workflow_after_prepass': 'flutter_quality.yml'})
        self.assertEqual(data['prior_blockers'], [{'ref': 'P1', 'finding_id': 'F1'}])
        self.assertEqual(data['previous_review']['blocking_findings'], [finding(1)])
        self.assertIn({'round': 1, 'paths': [older['path']]}, data['finding_history_index'])
        history = json.loads(Path(data['review_history_path']).read_text())['review_history']
        self.assertEqual(history[0]['result']['findings'], [older])
        self.assertEqual(history[1]['result'], prior)
        self.assertNotIn(older['body'], path.read_text())
        self.assertEqual(path.read_text().count(finding(1)['body']), 1)
        self.assertNotIn(self.cfg.token, path.read_text())
        prompt = rev.review_prompt(self.cfg, self.s, path, extended=True)
        self.assertIn('Do not stop after the first', prompt)
        self.assertIn('the controller dispatches it after pre-pass', prompt)
        self.assertIn('Reserve coverage_gaps for material uncertainty', prompt)

    def test_recheck_delta_preserves_full_scope_and_limits_prior_evidence(self):
        def git(*args):
            return core.run_command(['git', *args], cwd=self.checkout)

        def commit(label, changes):
            for filename, content in changes.items():
                (self.checkout / filename).write_text(content)
            git('add', '--all')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', 'commit', '-m', label)
            return git('rev-parse', 'HEAD')

        git('init')
        base = commit('Base', {'reverted.txt': 'original'})
        old = commit('Reviewed', {'asset.txt': 'asset', 'caller.txt': 'original caller',
                                  'grouped.txt': 'changes with caller', 'reverted.txt': 'change to revert'})
        new = commit('Repaired', {'caller.txt': 'repaired', 'reverted.txt': 'original', 'new.txt': 'added'})
        git('update-ref', 'refs/remotes/origin/main', base)
        old_scope = rev.review_scope(self.cfg, self.checkout, old)
        new_scope = rev.review_scope(self.cfg, self.checkout, new)
        previous = {'sha': old, 'review_scope': old_scope, 'result': {'file_coverage': [
            {'paths': ['asset.txt'], 'evidence': 'Independent asset provenance'},
            {'paths': ['caller.txt', 'grouped.txt'], 'evidence': 'Related behavior'},
            {'paths': ['reverted.txt'], 'evidence': 'Prior implementation'}]}}

        delta = rev.review_delta(self.checkout, new_scope, previous)
        self.assertEqual(delta['changed_paths'], {'caller.txt': 'M', 'new.txt': 'A', 'reverted.txt': 'M'})
        self.assertEqual(delta['paths_with_prior_evidence'], ['asset.txt'])
        self.assertEqual(set(new_scope['changed_files']), {'asset.txt', 'caller.txt', 'grouped.txt', 'new.txt'})
        self.assertIsNone(rev.review_delta(self.checkout, {**new_scope, 'comparison_base_sha': old}, previous))
        previous['result']['coverage_gaps'] = ['Missing asset evidence']
        self.assertEqual(rev.review_delta(self.checkout, new_scope, previous)['paths_with_prior_evidence'], [])

    def test_config_fallback_and_overrides(self):
        with patch.dict(os.environ, {'CODEX_REVIEW_EFFORT': 'high', 'CODEX_INITIAL_REVIEW_EFFORT': '', 'CODEX_RECHECK_EFFORT': ''}):
            self.assertEqual(rev.config()['initial_effort'], 'high')
            self.assertEqual(rev.config()['recheck_effort'], 'high')
        with patch.dict(os.environ, {'CODEX_INITIAL_REVIEW_EFFORT': 'high', 'CODEX_RECHECK_EFFORT': 'medium'}):
            self.assertEqual(rev.config()['recheck_effort'], 'medium')
        with patch.dict(os.environ, {'CODEX_RECHECK_EFFORT': 'invalid'}), self.assertRaises(ValueError):
            rev.config()

    def test_agent_stream_records_reported_usage_and_keeps_quota_resume(self):
        # Real local subprocess, not a live Codex call. No usage estimates.
        bin = self.root/'fake-codex'
        bin.write_text('''#!%s
import json, os, pathlib, sys
args=sys.argv[1:]
print(json.dumps({'type':'thread.started','thread_id':'test-thread'}),flush=True)
if os.environ.get('FAKE_QUOTA')=='1':
 print(json.dumps({'type':'turn.failed','error':{'message':"You've hit your usage limit"}}),flush=True)
 sys.exit(1)
pathlib.Path(args[args.index('--output-last-message')+1]).write_text('Done')
print(json.dumps({'type':'turn.completed','usage':{'input_tokens':100,'output_tokens':12,'cached_input_tokens':20}}),flush=True)
''' % sys.executable)
        bin.chmod(0o700)
        out = self.logs/'fake.out'
        self.s.update(review_running_sha=self.sha, stage='review')
        env = {'OPENAI_CODEX_BIN': str(bin), 'CODEX_INITIAL_REVIEW_EFFORT': 'high', 'CODEX_RECHECK_EFFORT': 'medium', 'FAKE_QUOTA': '1'}
        with patch.dict(os.environ, env):
            with self.assertRaises(core.WorkerError) as exc:
                rev.agent_run(self.cfg, self.s, self.checkout, 'Review', 'review', out)
            self.assertEqual(exc.exception.kind, 'quota')
            self.assertEqual(self.s['review_session'], 'test-thread')
            self.assertFalse(self.s['review_completed'])
            self.assertEqual(self.s['agent_invocations'][-1]['usage'], [])
            with patch.dict(os.environ, {'FAKE_QUOTA': '0'}):
                rev.agent_run(self.cfg, self.s, self.checkout, 'Resume review', 'review', out)
            self.assertEqual(self.s['agent_invocations'][-1]['effort'], 'high')
            self.assertEqual(self.s['agent_invocations'][-1]['usage'][0]['output_tokens'], 12)
            self.assertTrue(self.s['review_completed'])
            self.s.update(review_running_sha=self.next_sha, review_mode='recheck', review_session=None,
                          reviewed_sha=self.sha, review_rounds=1, result=result([finding(1)]))
            rev.archive_review(self.s)
            with patch.dict(os.environ, {'FAKE_QUOTA': '0'}):
                rev.agent_run(self.cfg, self.s, self.checkout, 'Recheck', 'review', out)
            self.assertEqual(self.s['agent_invocations'][-1]['effort'], 'medium')
        self.assertEqual(rev.load_state(self.cfg, self.s['key'])['agent_invocations'][-1]['status'], 'completed')


if __name__ == '__main__':
    unittest.main()
