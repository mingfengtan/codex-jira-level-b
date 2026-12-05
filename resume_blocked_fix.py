#!/usr/bin/env python3
"""Resume a completed repair blocked only on owner-supplied evidence.
For review contracts V2 and V3 with fix contract V2. Default is read-only
with respect to checkpoint, Jira, GitHub and worktree (takes worker lock).
Operator must inspect the patch and verify every external blocker's evidence.
Does not grant PASS, approve a gate, modify code, commit, push, or invoke Codex.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def recover(core, rev, cfg, key, plan_path, expected_sha, expected_round, external_ids, apply=False):
    require(core.valid_issue_key(key, cfg), 'Expected an actual Jira issue key in configured project')
    with core.single_worker_lock(cfg.worktree_root):
        s = rev.load_state(cfg, key)
        require(s is not None, 'No review checkpoint')
        require(s.get('stage') == 'manual' and (s.get('error') or '').startswith('Fix batch has blocked findings; inspect '),
                'Not a completed blocked-fix stop; use the appropriate recovery path')
        require(s.get('active_pid') is None and s.get('fix_completed') is True and s.get('review_completed') is True,
                'Active process or incomplete review/fix')
        require(s.get('reviewed_sha') == s.get('review_running_sha') == expected_sha and s.get('fix_rounds') == expected_round,
                'Unexpected saved revision or fix round')
        version = s.get('review_contract_version')
        require(s.get('fix_contract_version') == 2 and version in {2, 3}, 'Unsupported review contract')
        require(s.get('source') != 'github' and s.get('jira_key', key) == key, 'Only Jira-backed reviews supported')
        logs = rev.review_dir(cfg) / 'logs'
        context = read_json(logs / f'{key}.review-context.json')
        require(context.get('head_sha') == expected_sha, 'Saved context revision mismatch')
        previous = rev.previous_review(s, expected_sha)
        owner_ids = set()
        if version == 3:
            # A same-HEAD owner re-review may have used a prior review on the
            # same SHA. Validate against the original context, not a guessed
            # previous revision after owner_resume_round has been cleared.
            require('previous_review' in context, 'Missing V3 prior review context')
            previous = context['previous_review']
            if previous is not None:
                require(any(e.get('sha') == previous.get('sha') and e.get('round') == previous.get('round')
                            and e.get('result') == previous.get('result') and e['round'] < s['review_rounds']
                            for e in s.get('review_history', [])), 'Prior review context mismatch')
                owner_ids = {i for e in s.get('owner_evidence', [])
                             if e['sha'] == previous['sha'] and e['round'] == previous['round']
                             and e['head_sha'] == expected_sha for i in e['findings']}
            else:
                require(not any(e['round'] < s['review_rounds'] for e in s.get('review_history', [])),
                        'Missing previous review in V3 context')
        result = rev.load_result(logs / f'{key}.review.json', previous=previous, require_extended=True,
                                 **({'require_v3': True, 'owner_ids': owner_ids} if version == 3 else {}))
        require(result == s.get('result') and result['verdict'] == 'changes_requested', 'Saved review mismatch')
        report = rev.load_fix_report(logs / f'{key}.fix-report.{expected_round}.json', result)
        blocked = {d['id'] for d in report['dispositions'] if d['status'] == 'blocked'}
        require(blocked and blocked == set(external_ids) and len(external_ids) == len(blocked),
                f'Explicit --external-blocker IDs must exactly equal blocked dispositions: {sorted(blocked)}')
        require(any(d['status'] == 'fixed' for d in report['dispositions']), 'No completed code repair to preserve')
        require(all(d['status'] in {'fixed', 'blocked'} for d in report['dispositions']), 'Disputed findings require separate assessment')
        batch = read_json(logs / f'{key}.fix-batch.{expected_round}.json')
        require(context.get('head_sha') == expected_sha and batch.get('reviewed_sha') == expected_sha
                and batch.get('review_round') == s.get('review_rounds'), 'Saved context/batch revision mismatch')
        require(batch.get('blocking_findings') == rev.repair_findings(rev.normalize_findings(result)), 'Batch findings mismatch')
        if version == 3:
            require(batch.get('human_actions') == rev.human_findings(rev.normalize_findings(result)),
                    'Saved human-action queue mismatch')
        entry = rev.archive_review(s)
        require(entry is not None and entry.get('fix_report') == report, 'Archived fix report mismatch')
        repo = rev.repository_name(cfg)
        require(s.get('repo', repo) == repo and s.get('pr_url', '').rstrip('/') == f'https://github.com/{repo}/pull/{s["pr_number"]}',
                'PR identity mismatch')
        info = rev.pr_info(cfg, repo, s['pr_number'])
        rev.validate_pr_target(cfg, repo, info)
        require(info['head']['sha'] == expected_sha and info['head']['ref'] == s['branch'], 'Remote PR HEAD changed')
        wt = rev.review_dir(cfg) / 'worktrees' / f'{key}-fix'
        require(wt.is_dir(), 'Fix worktree missing')
        def git(*args):
            return core.run_command(['git', '-C', str(wt), *args])
        require(Path(git('rev-parse', '--show-toplevel')).resolve() == wt.resolve() and git('rev-parse', 'HEAD') == expected_sha,
                'Unexpected local worktree or revision')
        registered = core.run_command(['git', '-C', str(cfg.repo), 'worktree', 'list', '--porcelain'])
        require(any(line.startswith('worktree ') and Path(line[9:]).resolve() == wt.resolve() for line in registered.splitlines()),
                'Worktree not registered in configured repository')
        require(not git('ls-files', '-u'), 'Unmerged index entries')
        # require(not git('ls-files', '--others', '--exclude-standard'), 'Untracked files: inspect manually before recovery')
        require(not git('diff', '--cached', '--name-only'), 'Staged edits: inspect manually before recovery')
        require(bool(git('diff', '--name-only')), 'No existing tracked patch')
        print('Existing patch (inspect before --apply):\n' + git('diff', '--stat'))
        plan = core.read_plan(plan_path)
        core.validate_plan(plan, cfg.project)
        mapping = read_json(plan_path.with_name(plan_path.stem + '.applied.json'))['issues']
        ids = [i for i, k in mapping.items() if k == key]
        require(len(ids) == 1, 'Expected exactly one stable ID mapped to current issue')
        items = {item['id']: item for epic in plan['epics'] for task in epic['tasks'] for item in [task, *task.get('subtasks', [])]}
        require(ids[0] in items, 'Mapped issue not in active plan tasks')
        deps = items[ids[0]].get('depends_on', [])
        expected = {mapping[d] for d in deps}
        require(len(expected) == len(deps), 'Duplicate dependency mapping')
        jira = core.Jira(cfg)
        issue = jira.issue(key)
        require(core.issue_status(issue).casefold() == cfg.review_status.casefold(), 'Issue is not In Review')
        links = issue['fields'].get('issuelinks', [])
        inward = {link.get('inwardIssue', {}).get('key') for link in links if link.get('type', {}).get('name', '').casefold() == 'blocks'
                  and link.get('type', {}).get('inward', '').casefold() in {'is blocked by', 'blocked by'}}
        outward = {link.get('outwardIssue', {}).get('key') for link in links if link.get('type', {}).get('name', '').casefold() == 'blocks'}
        inward.discard(None)
        require(expected <= inward and not expected & outward, 'Missing/reversed expected Jira prerequisites')
        print(f'{ids[0]} -> {key}')
        for d in deps:
            print(f'  {d} -> {mapping[d]}')
        done = True
        for actual in sorted(inward):
            fields = jira.issue(actual)['fields']
            name = fields['status']['name']
            job = core.load_job(cfg, actual)
            print(f'  {actual}: {name}; recorded PR: {job.get("pr_url") if job else None}')
            done &= name.casefold() == 'done'
        require(done and jira.dependencies_satisfied(issue), 'Live prerequisites are not all Done/merged (known PRs)')
        if version == 3:
            import review_human
            live = review_human.prerequisite_context(cfg, s, jira, issue)
            require(Path(live['plan']).resolve() == plan_path.resolve(), 'Active V3 plan differs from recovery plan')
            require(not live['controller_blockers'], f'V3 prerequisite checks fail: {live["controller_blockers"]}')
        marker = f'Owner disposition for {key} fix round {expected_round}'
        desc = core.plain(issue['fields'].get('description'))
        owner = desc.rsplit(marker, 1)[-1].strip() if marker in desc else ''
        # Syntax only. The owner, NOT this script, must verify that the cited
        # evidence is authentic, complete and authorized and that no code defect
        # has been misclassified as external. The original review remains binding.
        evidence_present = bool(owner) and all(re.search(r'(?m)^\s*(?:[-*]\s*)?' + re.escape(i) + r':\s*VERIFIED\b[^\n]*', owner) for i in blocked)
        evidence_present = evidence_present and all(k in owner for k in expected) and expected_sha in owner
        print('Owner disposition syntax:', 'present' if evidence_present else 'missing/incomplete')
        print('Blocked findings (operator must verify external-only classification):')
        for d in report['dispositions']:
            if d['status'] == 'blocked':
                finding = next(f for f in result['findings'] if f['id'] == d['id'])
                print(f'  {d["id"]} [{finding.get("category", "legacy")}] {finding["path"]}:{finding["line"]}: {finding["body"]}')
                print(f'    Repair report: {d["evidence"]}')
        if not apply:
            print('Preflight finished; no checkpoint changed. Owner evidence must be genuine before --apply.')
            return
        require(evidence_present, 'Record owner disposition with all blocked IDs, prerequisite Jira keys and reviewed SHA in Jira description')
        backup = rev.write_private_json(logs / f'{key}.blocked-fix-recovery.{time.time_ns()}.json', s)
        entry['owner_recovery'] = {'at': core.instant(), 'head_sha': expected_sha,
                                   'fix_round': expected_round, 'external_blockers': sorted(blocked),
                                   'jira_owner_evidence': owner,
                                   'review_contract_version': version,
                                   'action': 'operator-authorized resume of existing patch at verification; no finding or gate approved by utility'}
        rev.stage_to(cfg, s, 'fix_verify')
        print(f'Resumed at fix_verify; counters unchanged. Backup: {backup}')
        print(f'Run normal review-run --issue-key {key}. Independent re-review and CI still required.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scheduler', type=Path, default=Path.cwd())
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--issue-key', required=True)
    p.add_argument('--sha', required=True)
    p.add_argument('--fix-round', type=int, required=True)
    p.add_argument('--external-blocker', action='append', required=True)
    p.add_argument('--apply', action='store_true', help='Owner authorizes existing patch after independently verifying evidence and inspecting diff')
    a = p.parse_args()
    root = a.scheduler.resolve()
    require((root / 'orchestrator.py').is_file() and (root / 'review_worker.py').is_file(), 'Point --scheduler at installed scheduler root')
    require(re.fullmatch(r'[a-f0-9]{40}', a.sha) and a.fix_round > 0, 'Supply full SHA and positive fix round')
    sys.path.insert(0, str(root))
    import orchestrator as core
    import review_worker as rev
    core.load_env(root / '.env')
    recover(core, rev, core.Config.from_env(), a.issue_key, (root / a.plan).resolve(), a.sha, a.fix_round, a.external_blocker, a.apply)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Refused recovery: {exc}', file=sys.stderr)
        sys.exit(1)
