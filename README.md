# Codex Jira engineering scheduler

The controller delivers authorized work through isolated implementation, automated host checks, independent AI review, bounded repairs and applicable CI. It records the verified revision and PR in a durable checkpoint. Jira can remain open for optional evaluation and manual resolution. See the [engineering delivery policy](ENGINEERING-POLICY.md).

## Setup and planning

~~~sh
python3 -m pip install -r requirements.txt
cp .env.example .env
~~~

Use Python 3.11 or newer. Authenticate Git, GitHub CLI and Codex on the worker host. Configure the Jira Cloud site, project, token, application repository root, base branch and a reliable `CHECK_COMMAND`. Keep credentials out of worktrees. Set `JIRA_PLAN_PATH` to the applied plan next to its `.applied.json` mapping.

~~~sh
python3 orchestrator.py plan path/to/project-brief.md --out plan.yaml
python3 orchestrator.py validate-plan plan.yaml
python3 orchestrator.py apply-plan plan.yaml --yes
python3 orchestrator.py audit-dependencies plan.yaml
~~~

Plan import creates missing issues and links. Changes to existing descriptions or obsolete links require explicit Jira edits. New issues await execution authorization.

## Ordinary execution

Set the intended executable Jira ticket to Ready with the configured `codex-ready` label. Epics, parents with subtasks, and retired reference records are skipped. Dependencies are checked against plan IDs, live Jira Blocks direction and an integrated PR revision reachable on the configured base. Independent issues can proceed while other PRs and Jira issues remain open.

~~~sh
python3 orchestrator.py tick --dry-run
python3 orchestrator.py tick
python3 orchestrator.py review-run --issue-key SSG-27
python3 orchestrator.py status
python3 orchestrator.py review-status
python3 orchestrator.py review-prerequisites SSG-27
~~~

Schedule `tick` on the authenticated worker host with Python, Git, gh, Codex and the application toolchain available. Each tick advances one coding checkpoint and one review checkpoint. `once` advances coding. `review-once` advances one review checkpoint. `review-run` follows the selected checkpoint through fixes and checks within a time budget. Use `--dry-run` for selection or `--max-minutes` to set the budget. `review-resume` and `review-retry` take a positional issue key and forward to the ordinary runner.

The Ready status and `codex-ready` label select new coding work. Automatic review follows open PRs from completed coding jobs and skips closed or merged PRs in both normal runs and previews.

The scheduler prefixes progress and error lines with ISO 8601 UTC timestamps, including when stdout or stderr is redirected to a file.

Set `CODEX_CODING_MODEL` and `CODEX_CODING_EFFORT` in `.env` to pin the model and reasoning effort for Jira ticket coding, including resumed sessions and test repairs before the PR. The worker prints its selection when it starts Codex. A blank model uses the Codex CLI default, and effort defaults to `medium`. Review and review fixes have their own settings.

Coding resumes fetch current Jira requirements and prerequisites. When those inputs match the prior snapshot, the agent can use evidence it already read in the same session and focus on the latest verification output.

Implementation, review and fixes stay within the current ticket's objective, acceptance criteria and implementation boundary. Blockers require a concrete requirement failure, a regression introduced by the PR, or a failing required automated check. Unrelated pre-existing defects receive advisory follow-up. Fixes use the smallest complete correction within the existing design and explain why each edited file is needed. Broad refactoring, new abstractions and dependency changes require evidence that a direct correction cannot satisfy the ticket.

Delivery requires passing host verification on the delivered revision, exhaustive independent review and green CI for Jira work. Advisory findings can accompany delivery. Existing integration can update the PR branch and trigger re-review. The owner retains merge, deployment and Jira resolution authority. `review-run --pr <number>` and `review-run --all` explicitly run GitHub-first reviews. Jira-backed PRs require current Jira context.

New reviews use a changed-file inventory from Git for the pinned comparison base and PR head. The review report must account for every path with evidence, including removed files. Paths can share an entry when the evidence applies to all of them. An incomplete inventory is retried as review work before publication or a fix round. Reviews still record material gaps that prevent a pass. The fix agent receives the complete blocker batch and the previous review so it can test recurring problems against the same production behavior.

Reviews account for requirements, state transitions, failure recovery, concurrency, boundaries and load, compatibility, and verification where applicable to the ticket and PR regressions. The reviewer traces behavior first, then checks the draft against the affected acceptance paths before returning a single batch. When a previous inventory is available for the same comparison base, Git identifies paths that changed since the previous review and paths where file evidence may still apply. Each recheck starts with the repair delta and previous blockers, accounts for the full PR and traces the impact on directly affected behavior. Both agents can look up earlier evidence to preserve verified corrections. Copied dependencies are examined through their pinned provenance, local modifications and the behavior the ticket relies on.

The fixer can dispute a finding with evidence. When every finding is disputed and the worktree is clean, the scheduler requests an independent review on the same commit. New review reports can explicitly dismiss a prior finding after independently verifying that it was incorrect, duplicated, or concerned an unrelated pre-existing defect. Unresolved ticket failures and PR regressions continue as blockers. Historical report formats remain readable, and in-progress sessions retain their saved report format.

New fix reports propose a behavioral commit title and a body summarizing changes and verification. The controller prefixes the Jira key and includes finding dispositions as evidence in the body. Older reports fall back to a subject describing the affected files.

After a passing review, a confirmed GitHub Actions test failure for that revision can start a CI repair. The worker saves failed test logs privately, reuses its local verification and non-force push stages, and reviews the new revision before checking CI again. The worker stops for failed setup or build steps, a missing log, or a failure it cannot tie to a test on the reviewed revision. `MAX_CI_TEST_REPAIRS` defaults to one repair per PR and is separate from review fixes and local test repairs. Set it to zero to disable this path. An explicit `review-run --issue-key` or `review-run --pr` rechecks a previously failed CI checkpoint.

## Recovery

Set `REVIEW_CI_WORKFLOW` to a workflow filename to dispatch CI after the current commit has a passing AI review. The workflow must support `expected_sha`, `review_request`, and `apple_builds` inputs and use `review_request` as its run name. The runner waits for that exact run and commit before final delivery. Configure the application workflow with `workflow_dispatch` and main-branch pushes so intermediate PR pushes do not run CI. Confirmed CI test failures still use `MAX_CI_TEST_REPAIRS`; each repaired commit needs another pre-pass and CI run. Existing user-initiated Apple checks remain available through the workflow's `apple_builds` input.

The review summary records pending controller checks, read-only limits on rerunning those checks, and optional device observations. Pre-pass still requires an independent review that accounts for the full change, resolves material coverage gaps, and reports zero blockers. The fixer receives coverage gaps as context for collecting evidence and addresses the blocking findings.

PR metadata reads bypass caches. After a push, HEAD waits use `REVIEW_HEAD_POLL_SECONDS` (default 3 seconds) for their retry checkpoint. Each new pending HEAD update gets its own `REVIEW_HEAD_WAIT_TIMEOUT` polling window. Each new CI wait similarly gets its own `REVIEW_CI_WAIT_TIMEOUT` window. Time spent reviewing, fixing and verifying between waits counts toward the overall `REVIEW_RUN_MAX_MINUTES` budget. Resuming `review-run` checks a saved wait immediately and starts a fresh polling window. Scheduler ticks also recheck pending HEAD and CI updates immediately.

The worker lock serializes coding, review, integration and checkpoint migration in `WORKTREE_ROOT`. Keep this directory and its partial worktrees during upgrades. The controller stops on unsafe worktrees, unexpected remote heads, conflicts or missing inputs. After diagnosing a coding infrastructure stop, use `recover <key> --retry-now`. `--adopt-worktree` explicitly adopts pre-journal coding work.

Run `migrate-checkpoints --dry-run` to preview legacy review migration or `migrate-checkpoints` to apply it under lock. Changed states get private backups. Obsolete human-only findings are recorded as retired. Saved reports, contexts, code findings and spent budgets remain available. The ordinary review runner also recognizes eligible legacy checkpoints. Inspect the exact cause and remaining budget with `review-status`.

`MAX_TEST_REPAIRS` limits initial coding repairs, `MAX_AUTO_REVIEW_FIXES` limits fixes per PR, and `MAX_REVIEW_TEST_REPAIRS` limits test repairs per fix round. See [.env.example](.env.example) for model, quota, host timeout and polling settings. Former approval settings and unrelated-PR limits have no execution effect.

Run controller tests with `python3 -m unittest discover -s tests`. See the [SSG Cycle 2 runbook](planning/second-development-cycle/README.md) for applied plans. The files in `upgrade/` record historical software versions.
