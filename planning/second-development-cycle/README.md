# SSG second development cycle

Start with the [revised requirements and acceptance proofs](cycle-adoption.md), then review the [implementation evidence](implementation-audit.md), [product decisions](product-decisions.md), and [human acceptance checklists](human-acceptance-checklist.md).

|Cumulative plan|New Epics|Executable tasks|Human gates|Projected new issues|
|---|---:|---:|---:|---:|
|[Offline](plan.offline.yaml)|4|34|7|45|
|[Comprehensive](plan.extended.yaml)|8|49|19|76|

The first new executable issue is SSG-R01 under mapped Epic SSG-E04. SSG-21 is its forecast. Additional tasks change some later forecasts. Use the [current issue index](issue-index.md) for stable IDs, and the staged ledger for actual Jira keys. Original task objects and Epic metadata are preserved, and only R01 is appended to an original Epic.

## Validate locally

From the workspace root, use the scheduler’s actual schema and validation entry point.

```sh
.venv/bin/python -B codex-jira-level-b/orchestrator.py validate-plan codex-jira-level-b/planning/second-development-cycle/plan.offline.yaml
.venv/bin/python -B codex-jira-level-b/orchestrator.py validate-plan codex-jira-level-b/planning/second-development-cycle/plan.extended.yaml
```

The [adoption verification record](cycle-adoption.md#validation) identifies what was verified during this revision. Application runtime evidence remains in the implementation audit.

## Import after owner authorization

1. Pause scheduled processing during import. Back up the original plan and mapping and any existing staging state. Confirm the known Jira keys and their 30 directed blockers. Confirm no other worker or import writes to the staging ledger.
2. Stage one cumulative plan with one ledger. The scheduler resolves the ledger from the plan filename, so use the same durable `application-stage/plan.yaml` and its sibling `plan.applied.json` for both variants. Seed the staging ledger once from the original. If any draft issues were already imported, preserve and reconcile that existing staged ledger before applying this revision.
3. Verify that the staged ledger includes every original ID with its original Jira key. Inspect any interrupted creation by stable ID, especially a remote success recorded before local persistence. Each new issue description has a `Stable plan ID` line to aid reconciliation.
4. Apply, run a read-only dependency audit and inspect the audit output for each expected link. The audit can return exit zero while reporting problems. Verify imported issue titles, criteria, type, priority and owner assignments. All issues start unapproved.

Initial setup for a new staging directory only, from `codex-jira-level-b`. The two copy operations avoid overwriting prior staging state. Perform the ledger check above before applying.

```sh
mkdir -p planning/second-development-cycle/application-stage
cp -n plan.applied.json planning/second-development-cycle/application-stage/plan.applied.json
cp -n planning/second-development-cycle/plan.offline.yaml planning/second-development-cycle/application-stage/plan.yaml
../.venv/bin/python -B orchestrator.py validate-plan planning/second-development-cycle/application-stage/plan.yaml
```

After the ledger check and authorization to write Jira:

```sh
../.venv/bin/python -B orchestrator.py apply-plan planning/second-development-cycle/application-stage/plan.yaml --yes
../.venv/bin/python -B orchestrator.py audit-dependencies planning/second-development-cycle/application-stage/plan.yaml
```

For the later comprehensive import, back up the staging pair and replace only the staged YAML. Keep the existing staged ledger. Reconcile any approved interim edits before validation. For already-mapped keys, `apply-plan` does not update Jira issue bodies or remove obsolete links. Review required edits to any previously imported draft tickets explicitly before applying. Bootstrap generation targets P0/P1 and rejects these cumulative plans.

## Authorize one issue at a time with the current scheduler

Human gates are Jira Tasks under the supported schema. Assign each G issue to the owner and reserve gate acceptance for the owner in Jira. The Ready status and `codex-ready` label are only for individually authorized executable issues. Keep the label absent on G issues. The worker recognizes existing inward blockers and checks their Done **category**. A missing link or a rejected gate filed in a Done-category status can pass that check. Treat human acceptance as the owner’s recorded affirmative decision and verify the actual graph.

1. Before each authorization, stop scheduled processing while checking the issue. Confirm the real mapped key and exact revision of criteria. Run the dependency audit against the **staged** plan and insist on `OK` for the reviewed scope. Inspect live blockers for direction, type and any obsolete or additional links. Check all prerequisite PRs merged and verify the owner’s affirmative decision and evidence on all upstream G issues. Leave work waiting on a rejected, deferred, cancelled or unavailable gate unapproved.
2. Ensure only the intended new issue is eligible. Put applicable approved decision values in the Jira body or versioned application documentation. Set the reviewed executable to Ready and add `codex-ready`. Run `orchestrator.py once --dry-run` and inspect the selected issue. A reported recovery job needs its own identity and approval verification before processing.
3. Run the reviewed issue once, then retain the human PR review and merge process. Verify the applicable evidence and explicitly accept each G issue before closing it. Resume unattended processing of gated work only if an approved Jira workflow or scheduler control independently enforces gate identity, required link existence and affirmative owner acceptance.

Use the offline path through G06 for complete offline play. Designer acceptance is G07. G14 → R41 → G15 applies to an offline candidate. Commercial, download and contest production preparation each have their own requirements and gate. G19 applies to the full feature-enabled candidate. Submission, service activation, account creation and expenditure require their explicit owner decisions.

## Physical coin acquisition extension

The staged ledger now contains 64 imported IDs. [The incremental coin extension instructions](coin-acquisition-extension.md) describe R49, required imported-ticket body updates, nine new dependency links, validation and the exact staged apply commands. Preserve this existing staged ledger when applying.
