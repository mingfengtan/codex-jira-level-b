# Review human-action separation (V3)

> Historical upgrade notes. Use the current [scheduler runbook](../README.md) for execution and checkpoint recovery.

## Installation and activation

Baseline: integration-guards archive + review-completeness v2 + review-coverage-hotfix. Stop all active and scheduled workers. Run the package installer without `--apply` first, then with `--apply` if fingerprints match. Backups are created outside the scheduler. No YAML, ledger, `.env`, application files or runtime checkpoints are changed by installation.

Add to the scheduler's `.env` (not the parent workspace):

```dotenv
REVIEW_SEPARATE_HUMAN_ACTIONS=true
REVIEW_PLAN_PATH=planning/second-development-cycle/application-stage/plan.yaml
```

Use the actual active staged plan. The mapping must be its sibling `<stem>.applied.json`. A relative path is resolved from the scheduler root. The new schema is used for new review sessions after activation; old completed and interrupted V1/V2 sessions retain their original contracts. V3 remains in effect on subsequent heads for checkpoints that have adopted it, even if the activation flag is later removed. Do not disable the flag as a recovery method. Keep existing model settings and fix budgets; keep `REVIEW_REQUIRE_CI=true` for required CI. `CODEX_INITIAL_REVIEW_EFFORT=high`, `CODEX_RECHECK_EFFORT=medium`, `CODEX_FIX_EFFORT=medium` are reasonable existing settings. The integration worker uses recheck effort after a prior review, but still requires a fresh full-diff review of the integrated SHA.

From the scheduler root, using the workspace virtual environment if applicable:

```bash
../.venv/bin/python -m unittest discover -s tests -p 'test_review*.py' -v
../.venv/bin/python orchestrator.py review-prerequisites SSG-25
```

The prerequisite command performs read-only Jira/GitHub queries; no model calls. It prints the actual stable-ID mapping, expected edges, live prerequisite statuses, descriptions and recorded PR evidence. It checks exact Done status (not just status category), expected inward Blocks links, reversed/missing links, unrecognized inward Blocks relations, and known PR merged state/base/merge commit. It refuses missing/ambiguous plan mappings. A prerequisite with no recorded PR is explicitly reported as unknown, not certified merged. Jira descriptions are evidence, not proof of owner identity/acceptance. Use affirmative records in Jira and the relevant reviewed-build documentation. No approval is inferred from a Done status. This is review-side enforcement; the coding dispatcher's eligibility logic is unchanged.

## Behavior

- `code_fix`: critical/high/medium engineering findings including tests and editable documentation. Agent A receives only these as mandatory repair IDs. The prompt requires root-cause investigation, related edge cases, coherent repairs, focused regression tests and self-review. Low-only advisory findings are not automatic work.
- `human_action`: critical/high/medium external owner/evidence findings. These are reference-only in the fix batch. They remain blocking for PASS but do not consume a repair round. Mixed batches can verify, commit, push and independently recheck the code fixes without waiting for external evidence. A real blocked engineering disposition still stops for inspection, preserving the worktree.
- `advisory`: low only, does not block.
- Genuine material code-review coverage gaps still prevent PASS; malformed or inconsistent model outputs fail closed. A typed unresolved engineering finding cannot be relabeled as a human action by the next reviewer. Unresolved human actions cannot be marked fixed without a matching owner-evidence record and independent verification. Legacy findings are not automatically reclassified by text matching.
- `awaiting_human`: no more automated review/fix invocations for that checkpoint until explicit evidence resume. Ordinary review-run/tick skips this state; review-retry is not a bypass. The original review/history and counters remain intact. Controller prerequisite failures also pause a code PASS before CI certification. A later invocation rechecks prerequisites even for an existing V3 passed checkpoint.
- After a new commit, Agent B rechecks previous findings and the full PR. Review history includes code/human counts and repeated code-finding paths (a diagnostic signal, not proof of a shared root cause). No automatic merge, Jira Done transition, budget increase or test waiver is introduced.

## Resume a V3 human-action wait

```bash
python3 orchestrator.py review-status
jq '{stage,human_wait,pr_number}' ~/.codex-jira-worktrees/review/SSG-XX.json
```

Create a local JSON file outside the application repository. Replace values with actual wait fields and independently verified evidence. The `head_sha` must match the current remote PR HEAD; `reviewed_sha` is the SHA of the waiting review. If no human finding IDs are pending, use an empty `findings` object. If controller blockers were reported, describe their verified resolution in `controller_evidence`.

```json
{
  "issue_key": "SSG-XX",
  "reviewed_sha": "FULL_WAITING_REVIEW_SHA",
  "head_sha": "FULL_CURRENT_REMOTE_PR_SHA",
  "review_round": 2,
  "findings": {
    "ACTUAL_FINDING_ID": "Owner acceptance date, reviewed build revision, evidence references and disposition"
  },
  "controller_evidence": "Actual prerequisite link/status/merge evidence, if required"
}
```

```bash
python3 orchestrator.py review-resume-human SSG-XX --evidence ~/owner-evidence.json
python3 orchestrator.py review-resume-human SSG-XX --evidence ~/owner-evidence.json --apply
python3 orchestrator.py review-run --issue-key SSG-XX
```

Preflight checks exact issue, waiting SHA, round, live PR HEAD, exact human finding IDs, Jira In Review and current prerequisite blockers. `--apply` is the operator's explicit attestation after checking the real evidence; it does not itself prove authenticity or approve the gate. It backs up the checkpoint. If a reviewer identified a human action, an evidence-aware independent recheck is required even at the same HEAD. A controller-only stop with prior code PASS and unchanged HEAD resumes CI directly (no model call). A changed HEAD requires fresh review; evidence is bound to the reviewed waiting round and current HEAD, and will not silently clear findings on a different subsequent SHA. If main advances again, normal integration/review safety remains. PR-only V3 checkpoints may use their PR state key instead of Jira key for the evidence-resume command.

## Existing SSG-25 V2 blocked fix

The upgrade intentionally does NOT auto-rewrite existing manual checkpoints. The earlier reusable recovery utility is now available via the scheduler command. For the provided SSG-25 round 1 report, resolve G01's actual missing owner/build evidence, inspect the seven-file diff, and append the previous owner-disposition section to SSG-25's Jira description (exact heading `Owner disposition for SSG-25 fix round 1`, `SSG25-04: VERIFIED`, full reviewed SHA and actual prerequisite Jira keys). Only if the gate is genuinely accepted and all reported blocked IDs are external:

```bash
python3 orchestrator.py review-resume-blocked-fix SSG-25 \
  --sha f7cb8799195798616b6ac90a2b20ea5624a9e026 \
  --fix-round 1 --external-blocker SSG25-04
```

If preflight passes and owner evidence is genuine, repeat with `--apply`, then run ordinary `review-run --issue-key SSG-25`. `--plan` can override REVIEW_PLAN_PATH for this legacy recovery command. It validates the old V2 artifacts, local patch and current PR, actual plan dependencies and evidence marker, backs up the checkpoint, and resumes at `fix_verify`. The repair is not repeated. The next fresh review uses V3 when enabled. This is not applicable if the checkpoint/HEAD has moved or the blocked finding is actually a code defect. Neither this command nor V3 waives real missing acceptance evidence or the required test run.

## Rollback and limitations

Installation preflight checks exact previous source fingerprints; if local source differs, inspect `changes.patch` rather than force-replacing. A source rollback after V3 state has been written may not be compatible with that state; keep both checkpoint backups and source backups and inspect before rolling back. Do not delete worktrees or reset counters to recover. The package does not change plans, requirements, acceptance criteria, or status labels. External service calls and model output are not live-tested here; the controller cannot authenticate textual owner evidence. Classification still depends on reviewer quality. A true engineering block or a malformed report still requires human intervention, and a misclassified V3 code finding must be inspected, not automatically converted to a human action. Missing/malformed active plan or credentials is a configuration error; use the prerequisite preflight before new review sessions. No claim of guaranteed quota savings or exhaustive defect discovery.
