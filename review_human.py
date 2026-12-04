"""Controller-owned prerequisite evidence. No model calls or Jira writes."""
from __future__ import annotations
import json
import os
from pathlib import Path
import orchestrator as core


def enabled():
    return os.getenv('REVIEW_SEPARATE_HUMAN_ACTIONS', 'false').lower() == 'true'


def prerequisite_context(cfg, state, jira, issue):
    """Compare declared plan edges with live Jira and inspect known PRs.

    Done/merged is not an affirmative owner acceptance. Descriptions are
    evidence for review, not trusted assertions of approval. Unknown PRs
    are reported rather than invented. Missing edges and non-Done status
    are controller blockers, independent of model verdict.
    """
    path_value = os.getenv('REVIEW_PLAN_PATH', '').strip()
    if not path_value:
        raise core.WorkerError('Set REVIEW_PLAN_PATH to the active staged plan for separated Jira reviews', 'manual')
    path = Path(path_value).expanduser()
    if not path.is_absolute():
        path = core.ROOT / path
    try:
        plan = core.read_plan(path)
        core.validate_plan(plan, cfg.project)
        mapping = json.loads(path.with_name(path.stem + '.applied.json').read_text())['issues']
        key = state.get('jira_key') or state['key']
        ids = [i for i, k in mapping.items() if k == key]
        items = {i['id']: i for e in plan['epics'] for t in e['tasks'] for i in [t, *t.get('subtasks', [])]}
        if len(ids) != 1 or ids[0] not in items:
            raise ValueError('Current Jira issue has no unique mapped task')
        deps = items[ids[0]].get('depends_on', [])
        expected = {d: mapping[d] for d in deps}
        if (len(set(expected.values())) != len(expected) or any(not core.valid_issue_key(k, cfg) for k in expected.values())
                or any(sum(v == k for v in mapping.values()) != 1 for k in expected.values())):
            raise ValueError('Invalid or duplicate prerequisite mapping')
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise core.WorkerError(f'Cannot verify active plan/mapping: {exc}', 'manual') from exc
    inward, outward, unknown = set(), set(), []
    for link in issue['fields'].get('issuelinks', []):
        typ = link.get('type', {})
        if typ.get('name', '').casefold() != 'blocks':
            continue
        if link.get('inwardIssue'):
            k = link['inwardIssue']['key']
            if typ.get('inward', '').casefold() in {'is blocked by', 'blocked by'}:
                inward.add(k)
            else:
                unknown.append(k)
        if link.get('outwardIssue'):
            outward.add(link['outwardIssue']['key'])
    errors = [f'Missing expected inward Blocks link: {k}' for k in sorted(set(expected.values()) - inward)]
    errors += [f'Reversed expected Blocks link: {k}' for k in sorted(set(expected.values()) & outward)]
    errors += [f'Unrecognized inward Blocks relation: {k}' for k in sorted(unknown)]
    rows = []
    for k in sorted(inward | set(expected.values())):
        fields = jira.issue(k)['fields']
        status = fields.get('status', {}).get('name', '')
        if status.casefold() != 'done':
            errors.append(f'{k}: status is {status!r}, not Done')
        job = core.load_job(cfg, k) if core.valid_issue_key(k, cfg) else None
        url = job.get('pr_url') if job else None
        pr = None
        if url:
            pr = json.loads(core.run_command(['gh', 'pr', 'view', url, '--json', 'state,mergedAt,mergeCommit,url,baseRefName'], cwd=cfg.repo, timeout=90))
            if (pr.get('state') != 'MERGED' or not pr.get('mergedAt') or not pr.get('mergeCommit')
                    or pr.get('url', '').rstrip('/') != url.rstrip('/') or pr.get('baseRefName') != cfg.base_branch):
                errors.append(f'{k}: recorded prerequisite PR is not verified merged to configured base')
        rows.append({'jira_key': k, 'stable_ids': [d for d, actual in expected.items() if actual == k],
                     'status': status, 'summary': fields.get('summary', ''),
                     'description': core.plain(fields.get('description')),
                     'issue_type': fields.get('issuetype', {}).get('name'),
                     'recorded_pr': url, 'pr_evidence': pr,
                     'pr_evidence_note': 'No checkpoint PR recorded; not proof of merge or owner acceptance' if not url else ''})
    return {'plan': str(path), 'stable_id': ids[0], 'expected_links': expected,
            'prerequisites': rows, 'controller_blockers': errors,
            'note': 'Live status and known PR evidence are not proof of human acceptance; inspect affirmative evidence separately.'}
