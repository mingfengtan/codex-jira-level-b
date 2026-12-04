"""Regression tests for v3 separated human/engineering review flow."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from contextlib import ExitStack
from unittest.mock import patch

import orchestrator as core
import review_worker as rev
import review_human as human
from test_review_loop import MockCfg
from test_review_completeness import finding, result


def typed(i, category='code_fix'):
    return {**finding(i, 'low' if category == 'advisory' else 'medium'), 'category': category}


class HumanActionTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.cfg = MockCfg(self.root)
        self.cfg.token = 'private-token'
        self.key = 'SSG-25'
        self.sha, self.next_sha = 'a'*40, 'b'*40
        self.job = {'key': self.key, 'stage': 'complete', 'branch': 'codex/SSG-25', 'pr_url': 'https://github.com/a/b/pull/12'}
        self.s = rev.create_state(self.cfg, self.job)
        self.s.update(review_contract_version=3, review_rounds=1, review_running_sha=self.sha,
                      reviewed_sha=self.sha, review_completed=True)
        self.info = {'number': 12, 'state': 'open', 'merged_at': None,
                     'head': {'sha': self.sha, 'ref': self.job['branch'], 'repo': {'full_name': 'a/b'}},
                     'base': {'ref': 'main'}, 'changed_files': 1}
        self.logs = rev.review_dir(self.cfg)/'logs'; self.logs.mkdir()
        self.stack = ExitStack(); self.addCleanup(self.stack.close)
        for target, method, value in [(rev,'repository_name','a/b'),(rev,'pr_info',self.info),
                                      (rev,'publish_review',None),(rev,'gh_pages',[]),
                                      (core,'all_jobs',[self.job])]:
            self.stack.enter_context(patch.object(target,method,return_value=value))
        self.jira = self.stack.enter_context(patch.object(core,'Jira'))
        self.jira.return_value.issue.return_value = {'fields': {'status':{'name':'In Review'}, 'description':'Actual evidence'}}
        self.context = self.stack.enter_context(patch.object(human,'prerequisite_context',return_value={'controller_blockers':[]}))
        self.stack.enter_context(patch.dict(os.environ, {'REVIEW_SEPARATE_HUMAN_ACTIONS':'true','AUTO_REVIEW_ENABLED':'true','AUTO_PR_INTEGRATION':'false','MAX_AUTO_REVIEW_FIXES':'2'}))

    def load(self, value, **kw):
        p=self.logs/'review.json'; p.write_text(json.dumps(value))
        return rev.load_result(p, require_extended=True, require_v3=True, **kw)

    def test_strict_schema_and_category_severity(self):
        self.assertEqual(self.load(result([typed(1),typed(2,'human_action'),typed(3,'advisory')]))['findings'][1]['category'],'human_action')
        with self.assertRaisesRegex(core.WorkerError,'category/severity'):
            self.load(result([{**typed(1),'category':'advisory'}]))
        with self.assertRaisesRegex(core.WorkerError,'Invalid or incomplete'):
            self.load(result([finding(1)]))

    def test_human_only_does_not_use_fix_budget_or_repeat_review(self):
        self.s.update(stage='publish', result=result([typed(2,'human_action')]),fix_rounds=2)
        with patch.object(rev,'agent_run') as agent, patch.object(rev,'pr_checks') as ci:
            rev.perform(self.cfg,self.s,auto_advance=True)
            self.assertEqual(self.s['stage'],'awaiting_human')
            rev.review_run(self.cfg,issue_key=self.key)
        agent.assert_not_called(); ci.assert_not_called()
        self.assertEqual(self.s['fix_rounds'],2)
        self.assertEqual(self.s['human_wait']['findings'][0]['id'],'F2')

    def test_mixed_batch_only_repairs_code_and_preserves_human_action(self):
        self.s.update(stage='publish', result=result([typed(1),typed(2,'human_action'),typed(3,'advisory')]))
        rev.perform(self.cfg,self.s)
        self.assertEqual(self.s['stage'],'fix_prepare')
        seen=[]
        def agent(cfg,s,path,prompt,role,out,schema=None):
            batch=json.loads((self.logs/f'{self.key}.fix-batch.1.json').read_text())
            self.assertEqual([f['id'] for f in batch['blocking_findings']],['F1'])
            self.assertEqual([f['id'] for f in batch['human_actions']],['F2'])
            self.assertIn('Self-review',prompt)
            out.write_text(json.dumps({'summary':'Fixed','dispositions':[{'id':'F1','status':'fixed','evidence':'test'}]}))
            s['fix_completed']=True; seen.append(role)
        # Let verification pause in a controlled environment failure; this
        # proves the batch was accepted and entered verification (not blocked).
        with patch.object(rev,'begin_worktree',return_value=self.root), patch.object(rev,'agent_run',side_effect=agent), \
             patch.object(rev,'verify_fix',return_value=(1,'Permission denied',self.logs/'verify.log')) as verify:
            rev.perform(self.cfg,self.s)
        verify.assert_called_once(); self.assertEqual(seen,['fix'])
        self.assertEqual(self.s['fix_rounds'],1)
        self.assertEqual(self.s['review_history'][-1]['fix_report']['dispositions'][0]['id'],'F1')
        self.assertEqual(self.s['result']['findings'][1]['category'],'human_action')

    def test_mixed_fix_commits_pushes_rechecks_then_waits_without_extra_repair(self):
        self.s.update(stage='fix',fix_rounds=1,fix_contract_version=2,
                      result=result([typed(1),typed(2,'human_action')]))
        calls=[]; local_head=self.sha
        def git(args, **kwargs):
            nonlocal local_head
            if 'commit' in args:
                local_head=self.next_sha; calls.append('commit')
            elif 'push' in args:
                self.info['head']['sha']=self.next_sha; calls.append('push')
            elif 'rev-parse' in args:
                return local_head
            elif 'diff' in args:
                return 'lib/game.dart'
            return ''
        def agent(cfg,s,path,prompt,role,out,schema=None):
            calls.append(role)
            if role=='fix':
                out.write_text(json.dumps({'summary':'Fixed code','dispositions':[{'id':'F1','status':'fixed','evidence':'regression'}]}))
                s['fix_completed']=True
            else:
                self.assertEqual(s['review_mode'],'recheck')
                out.write_text(json.dumps(result([typed(3,'human_action')], prior=[
                    {'ref':'P1','status':'fixed','current_finding_id':'','evidence':'regression verified'},
                    {'ref':'P2','status':'still_open','current_finding_id':'F3','evidence':'owner evidence pending'}])))
                s['review_completed']=True
        with patch.object(rev,'begin_worktree',return_value=self.root),patch.object(rev,'forget_worktree'), \
             patch.object(core,'run_command',side_effect=git),patch.object(rev,'agent_run',side_effect=agent), \
             patch.object(rev,'verify_fix',return_value=(0,'tests passed',self.logs/'verify.log')),patch.object(rev,'pr_checks') as ci:
            rev.perform(self.cfg,self.s,auto_advance=True)
        ci.assert_not_called(); self.assertEqual(calls,['fix','commit','push','review'])
        self.assertEqual(self.s['stage'],'awaiting_human')
        self.assertEqual(self.s['fix_rounds'],1)
        self.assertEqual(self.s['human_wait']['sha'],self.next_sha)
        self.assertEqual(self.s['human_wait']['findings'][0]['id'],'F3')

    def test_integration_with_prior_review_selects_recheck_effort(self):
        self.s.update(stage='integrate_recheck',result=result([typed(1)]),integration_source_sha=self.sha)
        self.info['head']['sha']=self.next_sha
        with patch.object(rev,'forget_worktree'),patch.object(core,'run_command',return_value=self.next_sha):
            rev.integration_worker.perform_stage(self.cfg,self.s,rev)
        self.assertEqual(self.s['stage'],'review')
        self.assertEqual(self.s['review_mode'],'recheck')
        self.assertEqual(rev.previous_review(self.s,self.next_sha)['sha'],self.sha)

    def test_completed_v2_output_is_not_rerun_after_enabling_v3(self):
        self.s.update(stage='review',review_contract_version=2,review_completed=True,reviewed_sha=None,review_rounds=0)
        (self.logs/f'{self.key}.review.json').write_text(json.dumps(result([])))
        with patch.object(rev,'begin_worktree',return_value=self.root),patch.object(core,'run_command',return_value=self.sha), \
             patch.object(rev,'agent_run') as agent,patch.object(rev,'pr_checks',return_value='passed'),patch.object(rev,'forget_worktree'):
            rev.perform(self.cfg,self.s,auto_advance=True)
        agent.assert_not_called(); self.assertEqual(self.s['stage'],'passed')
        self.assertEqual(self.s['review_contract_version'],2)

    def test_code_blocked_remains_manual(self):
        self.s.update(stage='fix',fix_rounds=1,fix_contract_version=2,result=result([typed(1),typed(2,'human_action')]))
        def agent(cfg,s,path,prompt,role,out,schema=None):
            out.write_text(json.dumps({'summary':'Blocked','dispositions':[{'id':'F1','status':'blocked','evidence':'Cannot implement'}]})); s['fix_completed']=True
        with patch.object(rev,'begin_worktree',return_value=self.root),patch.object(rev,'agent_run',side_effect=agent),patch.object(rev,'verify_fix') as verify:
            rev.perform(self.cfg,self.s)
        verify.assert_not_called(); self.assertEqual(self.s['stage'],'manual')

    def test_human_cannot_clear_without_owner_evidence(self):
        old={'sha':self.sha,'round':1,'result':result([typed(2,'human_action')])}
        dispositions=[{'ref':'P1','status':'fixed','current_finding_id':'','evidence':'Owner evidence inspected'}]
        with self.assertRaisesRegex(core.WorkerError,'explicit owner evidence'):
            self.load(result([],prior=dispositions),previous=old)
        self.assertEqual(self.load(result([],prior=dispositions),previous=old,owner_ids={'F2'})['verdict'],'pass')

    def test_code_cannot_be_reclassified_as_human(self):
        old={'result':result([typed(1)])}
        d=[{'ref':'P1','status':'still_open','current_finding_id':'F2','evidence':'Still present'}]
        with self.assertRaisesRegex(core.WorkerError,'downgraded'):
            self.load(result([typed(2,'human_action')],prior=d),previous=old)

    def make_wait(self, controller=False):
        self.s.update(result=result([] if controller else [typed(2,'human_action')]))
        rev.archive_review(self.s)
        rev.await_human(self.cfg,self.s,'Evidence',[] if controller else [typed(2,'human_action')],['Missing edge'] if controller else [])
        evidence={'issue_key':self.key,'reviewed_sha':self.sha,'head_sha':self.sha,'review_round':1,
                  'findings':{} if controller else {'F2':'Owner acceptance in Jira and named revision'},'controller_evidence':'Edge repaired'}
        p=self.root/'evidence.json'; p.write_text(json.dumps(evidence)); return p

    def test_owner_resume_same_head_review_and_ci(self):
        p=self.make_wait(); before=rev.review_state_file(self.cfg,self.key).read_bytes()
        with patch.object(rev,'agent_run') as agent:
            rev.review_resume_human(self.cfg,self.key,p)
        agent.assert_not_called(); self.assertEqual(before,rev.review_state_file(self.cfg,self.key).read_bytes())
        rev.review_resume_human(self.cfg,self.key,p,apply=True)
        s=rev.load_state(self.cfg,self.key)
        self.assertEqual(s['stage'],'review'); self.assertEqual(s['fix_rounds'],0)
        self.assertEqual(rev.previous_review(s,self.sha)['round'],1)
        def agent(cfg,state,path,prompt,role,out,schema=None):
            context=json.loads((self.logs/f'{self.key}.review-context.json').read_text())
            self.assertEqual(context['owner_evidence'][0]['findings'],{'F2':'Owner acceptance in Jira and named revision'})
            self.assertEqual(state['review_mode'],'recheck')
            out.write_text(json.dumps(result([],prior=[{'ref':'P1','status':'fixed','current_finding_id':'','evidence':'Verified owner acceptance'}])))
            state['review_completed']=True
        with patch.object(rev,'begin_worktree',return_value=self.root),patch.object(core,'run_command',return_value=self.sha), \
             patch.object(rev,'agent_run',side_effect=agent) as call,patch.object(rev,'pr_checks',return_value='passed'),patch.object(rev,'forget_worktree'):
            rev.perform(self.cfg,s,auto_advance=True)
        call.assert_called_once(); self.assertEqual(s['stage'],'passed'); self.assertEqual(s['review_rounds'],2); self.assertEqual(s['fix_rounds'],0)
        self.assertEqual(len(s['review_history']),2)

    def test_owner_resume_wrong_head_or_missing_ids_refused(self):
        p=self.make_wait(); before=rev.review_state_file(self.cfg,self.key).read_bytes()
        self.info['head']['sha']=self.next_sha
        with self.assertRaisesRegex(ValueError,'current remote HEAD'):
            rev.review_resume_human(self.cfg,self.key,p,apply=True)
        self.info['head']['sha']=self.sha
        evidence=json.loads(p.read_text()); evidence['findings']={}; p.write_text(json.dumps(evidence))
        with self.assertRaisesRegex(ValueError,'exactly'):
            rev.review_resume_human(self.cfg,self.key,p,apply=True)
        self.assertEqual(before,rev.review_state_file(self.cfg,self.key).read_bytes())

    def test_controller_blocker_prevents_ci_and_same_sha_resume_uses_pass(self):
        self.s.update(stage='ci',result=result([]))
        self.context.return_value={'controller_blockers':['Missing edge']}
        with patch.object(rev,'pr_checks') as ci:
            rev.perform(self.cfg,self.s,auto_advance=True)
        ci.assert_not_called(); self.assertEqual(self.s['stage'],'awaiting_human')
        p=self.make_wait(controller=True)
        with self.assertRaisesRegex(ValueError,'still fail'):
            rev.review_resume_human(self.cfg,self.key,p,apply=True)
        self.context.return_value={'controller_blockers':[]}
        rev.review_resume_human(self.cfg,self.key,p,apply=True)
        s=rev.load_state(self.cfg,self.key); self.assertEqual(s['stage'],'ci')
        with patch.object(rev,'agent_run') as agent,patch.object(rev,'pr_checks',return_value='passed'),patch.object(rev,'forget_worktree'):
            rev.perform(self.cfg,s,auto_advance=True)
        agent.assert_not_called(); self.assertEqual(s['stage'],'passed')

    def test_genuine_material_gap_still_blocks_pass(self):
        with self.assertRaisesRegex(core.WorkerError,'Material review coverage gaps'):
            self.load(result([],gaps=['Unreviewed code']))

    def test_repeated_path_metric_is_diagnostic_only(self):
        metrics=rev.review_metrics(result([typed(3)]),{'result':result([typed(1)])})
        self.assertEqual(metrics['repeated_code_paths'],['lib/game.dart'])
        self.assertEqual(metrics['code_blockers'],1)


class PrerequisiteTests(unittest.TestCase):
    def test_declared_edges_status_and_known_pr(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); cfg=MockCfg(root); plan=root/'plan.yaml'; plan.write_text('unused')
            plan.with_suffix('.applied.json').write_text(json.dumps({'issues':{'R03':'SSG-25','G01':'SSG-23','R01':'SSG-21'}}))
            data={'epics':[{'tasks':[{'id':'R03','depends_on':['G01','R01']}]}]}
            def issue(k):
                return {'fields':{'status':{'name':'Rejected' if k=='SSG-23' else 'Done'},'description':'Evidence','issuetype':{'name':'Task'}}}
            links=[{'type':{'name':'Blocks','inward':'is blocked by'},'inwardIssue':{'key':'SSG-21'}}]
            with patch.dict(os.environ,{'REVIEW_PLAN_PATH':str(plan)}),patch.object(core,'read_plan',return_value=data),patch.object(core,'validate_plan'), \
                 patch.object(core,'load_job',side_effect=lambda cfg,k:{'pr_url':'https://github.com/a/b/pull/1'} if k=='SSG-21' else None), \
                 patch.object(core,'run_command',return_value=json.dumps({'state':'OPEN'})):
                from types import SimpleNamespace
                result_=human.prerequisite_context(cfg,{'key':'SSG-25'},SimpleNamespace(issue=issue),{'fields':{'issuelinks':links}})
            self.assertEqual(result_['expected_links'],{'G01':'SSG-23','R01':'SSG-21'})
            self.assertEqual(len(result_['controller_blockers']),3)
            self.assertIn('not Done',' '.join(result_['controller_blockers']))
            self.assertIn('not verified merged',' '.join(result_['controller_blockers']))
            self.assertIn('Missing expected',' '.join(result_['controller_blockers']))


if __name__=='__main__': unittest.main()
