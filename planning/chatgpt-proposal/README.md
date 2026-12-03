# SSG next-cycle plan — installation and execution

## Files

- `requirements-gap-analysis.md`: comparison of original brief, refined brief and original plan, plus remediation rationale.
- `project_brief_followup.md`: incremental requirements for the next cycle; retain original briefs.
- `plan.offline.yaml`: recommended first import, cumulative P0/P1 + P1 recovery + P2, 36 new issues including four Epics and three human gates.
- `plan.extended.yaml`: complete cumulative roadmap through P4, 55 new issues including seven Epics and eight human gates. Includes every issue from offline plan with identical IDs/criteria/dependencies.
- `issue-index.md`: expected Jira creation order, stable plan IDs, types and dependency list for full plan.

The YAML files include all existing entries (4 Epics, 16 executable tasks) unchanged, except E04 has one appended audit task. This is deliberate: if all original issues are already mapped, apply-plan creates the first new **executable** issue before a new Epic, so SSG-21 is expected to be the audit. Jira assigns issue keys, not YAML IDs; forecast assumes no other issues are created and SSG-20 is the last allocated number. Neither live Jira nor application source was examined, and no tickets were created here.

## 1. Stop any scheduler processes and back up

From the existing scheduler directory, not the game repo:

```bash
cp plan.yaml plan.yaml.before-extension.bak
cp plan.applied.json plan.applied.json.before-extension.bak
```

If the mapping is missing, **stop**. Recover the mapping first rather than allowing duplicate issue creation. Keep checkpoints and worktrees intact. Check mapping before replacing the file:

```bash
python3 - <<'PY'
import json
from pathlib import Path
m = json.loads(Path('plan.applied.json').read_text())['issues']
expected = [f'SSG-E{i:02}' for i in range(1, 5)] + [f'SSG-{i:03}' for i in range(1, 17)]
missing = [k for k in expected if not m.get(k)]
if missing:
    raise SystemExit(f'STOP: original mapping missing {missing}')
values = [m[k] for k in expected]
if len(set(values)) != 20 or set(values) != {f'SSG-{i}' for i in range(1, 21)}:
    raise SystemExit('STOP: original mappings do not match the expected 20 Jira keys; inspect manually')
for k in expected:
    print(k, '->', m[k])
print('Original mapping present; verify these are the correct live Jira issues.')
PY
```

The check confirms local mapping shape, not live Jira status. Verify all mapped Jira issues are the intended original issues and Done after merge. If your Jira numbering differs, inspect rather than editing mappings blindly.

## 2. Apply the recommended offline variant

Extract the ZIP to a directory such as `~/Downloads/ssg-gap-closure/`. From the scheduler directory:

```bash
cp ~/Downloads/ssg-gap-closure/plan.offline.yaml plan.yaml
python3 orchestrator.py validate-plan plan.yaml
python3 orchestrator.py apply-plan plan.yaml --yes
python3 orchestrator.py audit-dependencies plan.yaml
```

If the audit reports reversed/missing links, inspect the report before using the existing repair command:

```bash
python3 orchestrator.py audit-dependencies plan.yaml --fix --yes
```

`apply-plan` looks for `plan.applied.json` next to `plan.yaml`; it reuses the original IDs and creates only missing entries/links. **Do not apply `plan.offline.yaml` or `plan.extended.yaml` under their downloaded names**, because each different stem has a different mapping filename. Do not call `plan` (overwrites output and targets P0/P1) or `bootstrap` / `tick --bootstrap` (rejects P2+). No scheduler code changes are required. Existing ticket descriptions are not rewritten by applying the plan; edit live issues explicitly if a later audit changes their criteria.

## 3. Execute the audit, then staged work

Find the issue mapped to `SSG-017` (expected Jira SSG-21). Review its criteria and set status Ready plus `codex-ready`. Leave all other new work unapproved until you have reviewed the audit findings.

```bash
python3 orchestrator.py tick --dry-run
python3 orchestrator.py tick
# Use the actual mapped key, if different from SSG-21:
python3 orchestrator.py review-run --issue-key SSG-21
```

Review audit evidence and approve needed P1 repair issues. Keep `MAX_UNMERGED_CODING_PRS=1` and `AUTO_PR_INTEGRATION=true` as in the integration-guards upgrade. Merge the PR, check the running app on user-visible changes, and mark the issue Done. All `[OWNER GATE]` issues are ordinary Jira Tasks with a deliberately blocking dependency role. Do not label them `codex-ready`; the scheduler does not have a special owner-gate type. Record the decisions or acceptance evidence and mark them Done manually only after approval. If an audit shows a repair is already implemented, verify its acceptance criteria and document evidence rather than creating duplicate code. If approval is withheld, leave the gate blocked and update later work as needed.

## 4. Optional full roadmap later

After accepting offline milestone, if you want P3/P4 issues, back up the current cumulative plan and mapping again. Provided the applied offline plan has not been independently edited, copy `plan.extended.yaml` over `plan.yaml` and use the same validate/apply/audit commands. If you edited or added plan items during the audit, merge the new P3/P4 Epics into your current plan preserving every existing stable ID, rather than replacing your newer entries. All P3/P4 items start unapproved. If the owner declines a service or feature, do not mark its gate Done as if authorized; defer that branch or explicitly revise the plan/dependencies before approving affected work. Release handoff can proceed bundled-only without downloads; shipping with optional monetization/downloads requires separate acceptance evidence.

## Validation performed

Both plans passed the actual `validate_plan` function and `plan.schema.yaml` from `codex-jira-integration-guards-upgrade.zip`. Original entries were compared structurally to the supplied plan and preserved; all new dependency references resolve to earlier executable/human-gate plan IDs, with no cycles or duplicate IDs. The full extension has 117 new explicit dependency edges. The offline plan is an exact subset of the full plan. Live Jira mappings, status transitions, app implementation and platform builds were not verified. No Jira writes, coding agent invocations or production service actions were performed.
