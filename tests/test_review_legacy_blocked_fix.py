import sys, tempfile, json, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import ExitStack
import resume_blocked_fix as tool, orchestrator as core, review_worker as rev
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); root=Path(self.tmp.name); self.cfg=SimpleNamespace(project='SSG',worktree_root=root/'wt',repo=root/'repo',review_status='In Review',base_branch='main'); self.key='SSG-25'; self.sha='f'*40; self.repo='a/b'; self.wt=rev.review_dir(self.cfg)/'worktrees/SSG-25-fix'; self.wt.mkdir(parents=True); self.logs=rev.review_dir(self.cfg)/'logs'; self.logs.mkdir(); self.plan=root/'plan.yaml'; self.plan.write_text('unused'); self.plan.with_suffix('.applied.json').write_text(json.dumps({'issues':{'R03':self.key,'G01':'SSG-23'}})); self.result={'verdict':'changes_requested','summary':'review','coverage_gaps':['missing approval'],'prior_dispositions':[],'findings':[{'id':i,'severity':'medium','path':'x','line':1,'body':i} for i in ['a','b']]}; self.report={'summary':'fix','dispositions':[{'id':'a','status':'fixed','evidence':'test'},{'id':'b','status':'blocked','evidence':'owner'}]}; self.s={'version':1,'key':self.key,'stage':'manual','error':'Fix batch has blocked findings; inspect x','active_pid':None,'fix_completed':True,'review_completed':True,'reviewed_sha':self.sha,'review_running_sha':self.sha,'review_rounds':1,'fix_rounds':1,'fix_contract_version':2,'review_contract_version':2,'result':self.result,'repo':self.repo,'pr_url':'https://github.com/a/b/pull/1','pr_number':1,'branch':'codex/SSG-25','review_history':[{'sha':self.sha,'round':1,'result':self.result,'fix_report':self.report}]}; rev.persist(self.cfg,self.s)
  for suffix,obj in [('review.json',self.result),('fix-report.1.json',self.report),('review-context.json',{'head_sha':self.sha}),('fix-batch.1.json',{'reviewed_sha':self.sha,'review_round':1,'blocking_findings':self.result['findings']})]: (self.logs/f'{self.key}.{suffix}').write_text(json.dumps(obj))
  self.desc=f'Owner disposition for SSG-25 fix round 1\nb: VERIFIED\nSSG-23 {self.sha}'; self.links=[{'type':{'name':'Blocks','inward':'is blocked by'},'inwardIssue':{'key':'SSG-23'}}]; self.remote_sha=self.sha; self.gate='Done'; self.stack=ExitStack(); self.addCleanup(self.stack.close)
  def jira_issue(k): return {'fields':{'status':{'name':'In Review' if k==self.key else self.gate},'description':self.desc,'issuelinks':self.links}}
  def run(cmd,*a,**kw):
   args=cmd[3:]; return {('rev-parse','--show-toplevel'):str(self.wt),('rev-parse','HEAD'):self.sha,('worktree','list','--porcelain'):'worktree '+str(self.wt),('diff','--name-only'):'x',('diff','--stat'):'x | 1 +',('ls-files','-u'):'',('ls-files','--others','--exclude-standard'):'',('diff','--cached','--name-only'):''}[tuple(args)]
  for mod,name,value in [(core,'read_plan',lambda p:{'epics':[{'tasks':[{'id':'R03','depends_on':['G01']}]}]}),(core,'validate_plan',lambda *a:None),(core,'run_command',run),(core,'load_job',lambda *a:None),(core,'Jira',lambda cfg:SimpleNamespace(issue=jira_issue,dependencies_satisfied=lambda i:True)),(rev,'repository_name',lambda cfg:self.repo),(rev,'pr_info',lambda *a:{'state':'open','head':{'sha':self.remote_sha,'ref':'codex/SSG-25','repo':{'full_name':self.repo}},'base':{'ref':'main'}})]: self.stack.enter_context(patch.object(mod,name,side_effect=value))
 def recover(self,apply=False,ids=['b']): tool.recover(core,rev,self.cfg,self.key,self.plan,self.sha,1,ids,apply)
 def test_preflight(self): self.recover(); self.assertEqual(rev.load_state(self.cfg,self.key)['stage'],'manual')
 def test_apply(self): self.recover(True); s=rev.load_state(self.cfg,self.key); self.assertEqual(s['stage'],'fix_verify'); self.assertEqual(s['fix_rounds'],1); self.assertEqual(s['result'],self.result); self.assertTrue(list(self.logs.glob('*.blocked-fix-recovery.*.json')))
 def test_missing_evidence(self): self.desc=''; self.assertRaises(ValueError,self.recover,True)
 def test_stale(self): self.remote_sha='a'*40; self.assertRaises(ValueError,self.recover,True)
 def test_links(self): self.links=[]; self.assertRaises(ValueError,self.recover,True)
 def test_wrong_ids(self): self.assertRaises(ValueError,self.recover,True,['a'])
 def test_gate_open(self): self.gate='To Do'; self.assertRaises(ValueError,self.recover,True)
if __name__=='__main__': unittest.main()
