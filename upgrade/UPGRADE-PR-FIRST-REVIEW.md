# Upgrade: Jira-optional GitHub PR review

> Historical upgrade notes. Use the current [scheduler runbook](../README.md) for execution and checkpoint recovery.

## Files to replace

Replace **both** `orchestrator.py` and `review_worker.py`. This package
includes the recent automatic implementation-test repair and configurable
review-fix budget changes. Do not overwrite `.env`, Jira plans, Git
repositories, or `~/.codex-jira-worktrees` saved checkpoints.

```bash
# Stop any running scheduler first.
cp orchestrator.py orchestrator.py.bak
cp review_worker.py review_worker.py.bak

# Adjust path to wherever you unpacked the archive:
cp /path/to/codex-jira-pr-review-upgrade/orchestrator.py ./orchestrator.py
cp /path/to/codex-jira-pr-review-upgrade/review_worker.py ./review_worker.py

python3 -m py_compile orchestrator.py review_worker.py
python3 orchestrator.py review-run --help
```

## Start a Jira-free review

Set `REPO_PATH`, `CHECK_COMMAND`, `AUTO_REVIEW_ENABLED=true` and optionally
`GIT_BASE_BRANCH` in `.env`. Verify `gh auth status` and Codex CLI login.

```bash
python3 orchestrator.py review-run --pr 25 --dry-run
python3 orchestrator.py review-run --pr 25
python3 orchestrator.py review-run --all --dry-run
python3 orchestrator.py review-run --all
python3 orchestrator.py review-status
```

`--pr`, `--all` and `--issue-key` are mutually exclusive, and omitting them
preserves the existing Jira-based selection behavior. `--all` is bounded by
`REVIEW_RUN_MAX_MINUTES` and `REVIEW_ALL_PER_PR_MINUTES`.

## Constraints and safety

- Same-repository PRs only (not forks); target branch must equal
  `GIT_BASE_BRANCH`. PRs must be open. Draft PRs are included.
- The review worker may **commit and push automatic fixes** to the selected
  PR branch if the independent reviewer requests changes. To disable automatic
  fixes, set `MAX_AUTO_REVIEW_FIXES=0`.
- A newly pushed PR commit clears stale approvals and restarts review. An
  external push during an active fix pauses the PR; it never force-pushes or
  overwrites the external commit or local in-progress fix worktree.
- Existing SSG Jira checkpoints are preserved and reused for matching PRs.
  PR-only checkpoints are stored separately using a repository-hashed key.
- GitHub CI and human merge remain mandatory according to existing policy.
- A completed AI review is advisory and never merges or transitions Jira Done.
- This upgrade does **not** implement automated Git merge-conflict resolution.

## Tests

Run the new tests locally with:

```bash
python3 -m unittest discover -s tests -p 'test_pr_review.py' -v
python3 -m unittest discover -s tests -p 'test_review*.py' -v
```

The full historical `test_recovery.py` suite may stall; test that separately
on your machine before deploying unattended execution.
