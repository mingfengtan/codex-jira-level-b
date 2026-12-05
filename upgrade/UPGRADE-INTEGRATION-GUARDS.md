# Upgrade: merged-PR coding gate + automatic latest-main integration

> Historical upgrade notes. Use the current [scheduler runbook](../README.md) for execution and checkpoint recovery.

Based on the previous **PR-first review** package. Existing Jira planning,
implementation, PR-first review, resume, quota checkpoints, and test repair remain.

## Changes

1. **New coding gate (`MAX_UNMERGED_CODING_PRS=1`)**: `once`, `tick`, and
   `tick --review` do **not start a NEW Jira coding job** if an earlier open
   same-repository PR from `codex/<JIRA_PROJECT_KEY>-N` is still unmerged.
   They still resume existing coding checkpoints. Manual/VS Code PRs aren't
   counted. `0` disables this gate (for intentionally parallel agents).
   If `gh` cannot check open PRs, new work is not started (fail closed).
2. **Jira dependencies**: `Blocks` links still require the blocker Jira issue
   to be Done; if the blocker has a scheduler-managed PR checkpoint, that PR
   must **also have been merged**, not merely marked Done in Jira.
3. **Fresh coding base**: new worktrees are created from freshly fetched
   `origin/main`. If main advances before the first Codex invocation,
   an untouched worktree safely fast-forwards. Partial edits are never reset.
   Base commit is stored as `base_sha` in new coding checkpoints.
4. **PR integration (`AUTO_PR_INTEGRATION=true`)**: Before starting Agent B
   review, before certifying CI, and when reopening a previously passed PR,
   check if latest `origin/main` is an ancestor of the PR SHA. If not,
   prepare a merge into an isolated PR integration worktree, ask Codex to
   resolve conflicts and remove duplicate behavior, run CHECK_COMMAND,
   allow bounded test repairs, create a merge commit, and push to **the same PR**.
   Agent B re-reviews its **new SHA**; CI must pass for that SHA.
5. **Safe recovery**: integration stages and Codex sessions are checkpointed.
   A concurrent remote update prevents pushing and requires inspection.
   Integration **never force-pushes**, auto-merges the PR, touches `main`,
   or closes a Jira issue. Manual merge remains your decision.

## Installation

Stop all active coding/review processes and back up the two older scripts:

```bash
cp orchestrator.py orchestrator.py.pre-integration.py
cp review_worker.py review_worker.py.pre-integration.py
```

Copy **all three** new Python files from this package into your scheduler dir:

```bash
cp /path/to/codex-jira-integrated-scheduler/{orchestrator.py,review_worker.py,integration_worker.py} .
python3 -m py_compile orchestrator.py review_worker.py integration_worker.py
```

Keep your `.env`, `plan.yaml`, Git repository, and
`~/.codex-jira-worktrees/` **unchanged**. Do not replace the existing
`.env` with the example; append these keys (or rely on the defaults):

```dotenv
MAX_UNMERGED_CODING_PRS=1
AUTO_PR_INTEGRATION=true
MAX_INTEGRATION_TEST_REPAIRS=2
# Optional: use the same model as the review-fix agent by omitting these
# CODEX_INTEGRATION_MODEL=...
# CODEX_INTEGRATION_EFFORT=medium
```

**Configuration precedence:** existing exported environment variables take
precedence over `.env` because the loader uses `os.environ.setdefault`.

## Commands

```bash
# Preview whether another ticket can begin (will show the gate when blocked):
python3 orchestrator.py tick --dry-run

# Start a new Jira coding ticket only after earlier coding PRs merged/closed:
python3 orchestrator.py once

# Integrate, deduplicate, review and verify an existing Jira PR:
python3 orchestrator.py review-run --issue-key SSG-14

# Or review any PR directly, with no Jira requirement:
python3 orchestrator.py review-run --pr 25

# Show stages / saved state:
python3 orchestrator.py review-status
```

`review-run` may enter `integrate_prepare`, `integrate`, `integrate_verify`,
`integrate_commit`, `integrate_push`, and `integrate_recheck`. You do **not**
need to run these individually; `review-run` advances them in one bounded
invocation and resumes from checkpoints after quota/timeout interruption.

`review-once` / `tick --review` remain **one-step** commands for cron-based
operation, whereas `review-run` is the continuous runner.

## Important boundaries

- This protects **new Jira coding jobs**. Work already started before the
  upgrade cannot be retroactively based on a newer `main`.
- A Jira dependency is honored only if it is linked via Jira `Blocks`.
  The global PR cap provides an additional conservative safety net for
  unlinked tasks. GitHub PR **merge**, not just successful CI, releases the cap.
- Codex's semantic reconciliation is best effort, not a proof that every
  duplicate behavior is removed. Review resulting commits and tests.
- The automatic integration worker can commit and push changes. Test it on a
  disposable PR before enabling unattended `review-run --all`.
- A PR can become outdated *again* after the runner exits, if another PR
  merges later. Re-run `review-run` before human merge and use GitHub branch
  protection / up-to-date checks.
- `MAX_AUTO_REVIEW_FIXES` still limits ordinary Agent B → Agent A fix cycles.
  Integration test-repair attempts have a separate cap.

## Tests

```bash
python3 -m unittest discover -s tests -p 'test_pr_integration.py' -v
python3 -m unittest discover -s tests -p 'test_review*.py' -v
python3 -m unittest discover -s tests -p 'test_pr_review.py' -v
```

`test_pr_integration.py` uses real disposable local Git repositories and a
mock Codex agent, checking conflicts, separate verification, normal push to
existing PR branch, review invalidation and concurrent external push safety.
It does not contact your real Jira/GitHub accounts or run Flutter.
