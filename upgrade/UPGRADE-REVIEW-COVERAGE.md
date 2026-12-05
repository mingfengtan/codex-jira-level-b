# Review coverage hotfix (for completeness v2)

> Historical upgrade notes. Use the current [scheduler runbook](../README.md) for execution and checkpoint recovery.

## Problem and change

V2 rejected any review with nonempty coverage_gaps before saving the findings to the checkpoint. A completed changes-requested report with actual blockers could therefore stop the review/fix loop. The same blanket condition existed in publication.

This hotfix retains coverage gaps in the structured review, history, publication and repair batch. It permits repairs of known blockers even while coverage is incomplete. A PASS with material gaps or blocking findings remains invalid. A changes-requested report without blocking findings also remains invalid. Prior finding disposition validation, fix budgets, CI, current-HEAD checks, integration, and human approval requirements remain in force.

The reviewer prompt distinguishes material review gaps from specifically authorized later human/device verification. Missing required acceptance evidence must not be treated as a passed test. The fixer must not invent approval, native evidence, or CI results. The hotfix does not automatically downgrade findings or provide a general manual-stop override.

## Install (scheduler only)

Stop all running/scheduled scheduler processes. From the extracted package:

```sh
python3 install_upgrade.py --target ~/work/projects/jira_integration/codex-jira-level-b
python3 install_upgrade.py --target ~/work/projects/jira_integration/codex-jira-level-b --apply
```

The installer checks the hashes of the previous completeness v2 review_worker.py and archived integration-guards orchestrator.py before applying; it backs up replaced files. It does not change .env, integration_worker.py, plans, mappings, application code, checkpoints or worktrees. No default config values change. Refuses unexpected local changes; reconcile locally rather than forcing an overwrite.

## Recover SSG-24

Review the current findings. Confirm the actual prerequisite mappings and merged PRs, provide truthful evidence in the Jira issue description or tracked verification documentation, and record any explicitly approved later human/device checks under the appropriate gate. This is not authorization to merge.

```sh
cd ~/work/projects/jira_integration/codex-jira-level-b
../.venv/bin/python -m unittest discover -s tests -p 'test_review*.py'
../.venv/bin/python orchestrator.py review-resume-coverage SSG-24
../.venv/bin/python orchestrator.py review-run --issue-key SSG-24
```

The new command only accepts the exact v2 manual coverage stop, completed v2 report with changes_requested and blocking findings, no active PID, matching saved context and PR HEAD, correct open same-repository PR/base/branch, and Jira In Review. It validates prior dispositions, makes a private checkpoint backup in review/logs and returns the checkpoint to the ordinary review stage. It does not rewrite the raw report, reset review or fix counters, start Codex, push commits, update Jira or merge. The subsequent normal review-run consumes the saved report without another review invocation if HEAD and integration prerequisites remain unchanged. If base integration produces a new revision, a fresh review is necessary.

If the fix budget is exhausted, the ordinary budget stop still applies; decide explicitly whether to authorize an additional fix round. This command cannot clear a gap-only PASS, unrelated manual stop, stale report or blocked fix disposition. Human assessment is still required for those cases. It does not solve the underlying human-gate enforcement limitation in the scheduler.

## Tests

54 offline review tests passed, including 6 new tests: recovery without repeat review, preserving raw JSON/checkpoint counters/gaps, stale HEAD rejection, unrelated stop rejection, PASS-with-gaps fail-closed, unchanged fix budget, and invalid prior dispositions rejection. No actual SSG application, Mac checkpoint, GitHub or Jira was accessed. The full recovery suite was not rerun.
