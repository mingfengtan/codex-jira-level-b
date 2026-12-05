# Review completeness and quota-efficiency upgrade

> Historical upgrade notes. Use the current [scheduler runbook](../README.md) for execution and checkpoint recovery.

Baseline: `codex-jira-integration-guards-upgrade.zip` (November 28, 2026).
This upgrade changes the reviewer/fixer pipeline, not the application or the planning pipeline. No Jira or GitHub writes are performed by the installer. Stop running/scheduled worker processes and wait for a safe checkpoint before installing.

## Install and configure

Use the package's `install_upgrade.py` with `--target /path/to/codex-jira-level-b`. The default is a read-only preflight; add `--apply` to install. The installer checks source fingerprints against the baseline or the exact upgraded files, refuses unknown versions or conflicts, and backs up existing changed files outside the scheduler directory. Use the printed backup path to restore old files if required. No `.env`, planning YAML, ledger, job checkpoint, application worktree, or original README is replaced. The installer does not acquire the scheduler's runtime lock: stopping all workers first is required. Reapplying the same upgrade is safe.

From the scheduler root, run:

```sh
python3 -m unittest discover -s tests -p 'test_review*.py' -v
python3 -m unittest discover -s tests -p 'test_pr*.py' -v
python3 -m unittest discover -s tests -v
```

Add these OPTIONAL settings to the existing `.env` (do not replace the file):

```dotenv
CODEX_INITIAL_REVIEW_EFFORT=high
CODEX_RECHECK_EFFORT=medium
```

Both use the existing `CODEX_REVIEW_EFFORT` if absent or blank. Existing model selection, `CODEX_FIX_EFFORT`, `MAX_AUTO_REVIEW_FIXES`, `MAX_REVIEW_TEST_REPAIRS`, CI, and integration settings are unchanged. Supported effort values are those of the existing scheduler: low, medium, high, xhigh. Actual model support depends on the installed Codex CLI and selected model. Recheck effort is used only for a known scheduler-generated repair with prior review evidence; externally changed or integrated PRs receive the initial-review effort. Keep both at high if quality demands it. Do not raise the fix-round limit merely to increase the number of findings.

## Normal operation

Existing CLI commands are unchanged. For the current approved PR:

```sh
python3 orchestrator.py review-run --issue-key SSG-24 --dry-run
python3 orchestrator.py review-run --issue-key SSG-24
python3 orchestrator.py review-status
```

Replace SSG-24 with the actual issue in review. The old `review-once` and `review-run --pr N` / `--all` interfaces are retained. A saved completed result is reused on its original SHA; an already-passed SHA is not automatically re-reviewed merely because the code is upgraded. An interrupted legacy session keeps its legacy output contract; new review and repair sessions use the expanded strict schema. Existing checkpoints retain version 1 and receive additive history fields; findings overwritten before this upgrade cannot be reconstructed.

## What changes in the pipeline

1. Agent B inspects the complete PR, affected call paths, tests, requirements and integration boundaries before reporting all independently actionable material defects. The controller includes the PR body and, for a Jira-linked job with configured credentials, the full Jira issue summary/description via a read-only request. GitHub-only work still does not need Jira credentials. Task data is untrusted. Agents retain the original read-only/workspace-write sandboxes and no provider credentials are added to their environment.
2. There is no numerical findings limit in either review schema. Exact duplicate observations are collapsed, preserving the strongest severity; genuinely distinct findings are retained. Critical/high/medium are blocking, low is advisory. A contradictory verdict, invalid schema, missing prior disposition or material coverage gap stops for human assessment instead of silently approving or repeatedly fixing. Large PR reviews may be published as numbered, deduplicated conversation comments rather than inline comments; every finding remains in the local result. Pagination is used for review/comment retrieval. API failures stop or retry under existing policy, not truncate.
3. Agent A receives a complete, permission-restricted JSON batch, with all blocking findings, advisory findings and additional deduplicated same-HEAD inline observations. The prompt points to the file rather than embedding a truncated JSON string. The file lives in the scheduler's review logs outside the application worktree. Agent A must account for every blocking ID as fixed, disputed or blocked with evidence. New structured fix reports are validated before verification; a blocked or incomplete report stops for human review. Test repairs preserve the same disposition contract. Agent A must not modify unrelated code or fix advisory-only issues just to remove comments.
4. New HEAD reviews invalidate stale approval, keep historical findings, verify prior blockers explicitly and inspect the current full diff. Previous fix claims are evidence, not approval. The model-reported fixed count is not a guarantee of correctness. Previously resolved issues must not be repeated unless actually reintroduced. CI and human merge remain mandatory when CI is configured as required.
5. Agent invocations, model/effort selection, raw reported `turn.completed` usage, severity counts, new finding counts, prior blocker dispositions and handoff counts are stored in the existing checkpoint. Exact-match/new-finding metrics are approximate because a reviewer may describe the same defect differently; prior blocker resolution counts come from the structured reviewer report. Missing token usage is not estimated. Token totals are not a direct measurement of subscription quota consumption.

## Local evidence

Under the configured `WORKTREE_ROOT` (normally `~/.codex-jira-worktrees`):

```text
review/<issue-or-PR-key>.json                         # version-1 state + review_history / agent_invocations
review/logs/<key>.review-context.json                 # current PR/Jira context, previous findings
review/logs/<key>.review.json                         # latest reviewer output
review/logs/<key>.fix-batch.<round>.json               # complete repair input
review/logs/<key>.fix-report.<round>.json              # structured repair dispositions
review/logs/<key>.fix-report.<round>.repair.<n>.json   # structured test-repair dispositions
review/logs/<key>-review.jsonl                       # raw review CLI events
review/logs/<key>-fix.jsonl                           # raw fix CLI events
```

The 24,000-byte *diagnostic tail* in the subprocess reader remains intentionally bounded; full raw events are in JSONL and complete structured findings are in the checkpoint/artifact. It no longer limits the findings handoff. Verification-output tails retain their existing behavior. The CLI/model still has context, output and quota limits. If the model explicitly reports a context-limit failure or cannot produce a complete valid result, stop for inspection rather than silently losing findings. Very large diffs may still need smaller PRs or human review. No guarantee of exhaustive defect detection or quota savings.

## Validation and limitations

Local offline tests exercise the actual state machine, real local git integration, fake CLI events, structured schemas, 20 blocking findings totaling over 80 KB, more than 100 comments, oversized GitHub review publication, exact deduplication, prior-finding verification, advisory-only PASS, and quota-session recovery. No real Codex, GitHub, Jira or Flutter invocation has been made against the live project by this upgrade. Review-worker tests use mocks/fake executables for external services. The new model output schema and external JSON-file access should be confirmed on the first live review. See TEST-RESULTS.md in the distribution for exact test results.

If the installed source has diverged from the baseline, the installer stops without replacing files. Merge the included `changes.patch` manually or provide the actual current source for adaptation. Do not reset worktrees or clear review checkpoints to install the upgrade. For a manual stop due to blocked/incomplete reports or material coverage gaps, inspect the saved result and local edits before any recovery; do not simply raise the automatic fix budget.
