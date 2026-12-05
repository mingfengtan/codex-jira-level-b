# SSG Cycle 2 quick start

Run from the scheduler checkout with its Python environment. The staged plan and mapping are applied.

~~~sh
python3 orchestrator.py validate-plan planning/second-development-cycle/application-stage/plan.yaml
python3 orchestrator.py audit-dependencies planning/second-development-cycle/application-stage/plan.yaml
python3 orchestrator.py tick --dry-run
python3 orchestrator.py review-status
~~~

Set intended executable issues to Ready with codex-ready. The worker checks their integrated prerequisites. Run `python3 orchestrator.py tick` for ordinary implementation and review. Run `python3 orchestrator.py review-run --issue-key SSG-27` to continue that saved PR directly with current context and remaining budget.

The delivery record identifies the tested revision and PR. Jira can remain open while you evaluate the delivered build and other work advances. Close it when satisfied or create another ticket for additional changes. See the [scheduler README](../../README.md).
