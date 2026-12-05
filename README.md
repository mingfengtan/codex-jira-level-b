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

Delivery requires passing host verification on the delivered revision, exhaustive independent review and green CI for Jira work. Advisory findings can accompany delivery. Existing integration can update the PR branch and trigger re-review. The owner retains merge, deployment and Jira resolution authority. `review-run --pr <number>` and `review-run --all` explicitly run GitHub-first reviews. Jira-backed PRs require current Jira context.

## Recovery

The worker lock serializes coding, review, integration and checkpoint migration in `WORKTREE_ROOT`. Keep this directory and its partial worktrees during upgrades. The controller stops on unsafe worktrees, unexpected remote heads, conflicts or missing inputs. After diagnosing a coding infrastructure stop, use `recover <key> --retry-now`. `--adopt-worktree` explicitly adopts pre-journal coding work.

Run `migrate-checkpoints --dry-run` to preview legacy review migration or `migrate-checkpoints` to apply it under lock. Changed states get private backups. Obsolete human-only findings are recorded as retired. Saved reports, contexts, code findings and spent budgets remain available. The ordinary review runner also recognizes eligible legacy checkpoints. Inspect the exact cause and remaining budget with `review-status`.

`MAX_TEST_REPAIRS` limits initial coding repairs, `MAX_AUTO_REVIEW_FIXES` limits fixes per PR, and `MAX_REVIEW_TEST_REPAIRS` limits test repairs per fix round. See [.env.example](.env.example) for model, quota, host timeout and polling settings. Former approval settings and unrelated-PR limits have no execution effect.

Run controller tests with `python3 -m unittest discover -s tests`. See the [SSG Cycle 2 runbook](planning/second-development-cycle/README.md) for applied plans. The files in `upgrade/` record historical software versions.
