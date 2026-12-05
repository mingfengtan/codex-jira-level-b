# Incremental SSG-23 coin acquisition extension

> Historical record of the previous workflow. Current execution follows the [engineering policy](../../ENGINEERING-POLICY.md) and Cycle 2 plans.

## Approved source and open decisions

The authoritative source is [SSG-23 PD03 in the application repository](../../../ssg/docs/requirements/decisions/SSG-23-core-gameplay-decisions.md). It approves physical coin collection, optional collection routes, three coins initially, two on the second attempt, one on the third, and then one with probability 2/n or zero. Persistent per-coin rewards remain intended and distinct contacts still add ten attempt-score points.

The source explicitly labels retry indexing, count/reset lifecycle, prepared-opportunity persistence, stable claims versus spawn caps, failed-flight settlement, candidate selection, deterministic randomness, migration and claimed-coin scoring as proposed operational clarifications. G05, mapped to SSG-46, must resolve these before R49 becomes Ready. In particular, fourth-attempt 2/3 is a proposed example. This extension does not select between it and fourth-attempt 2/4, choose a coin cap, or settle currency timing. Owner-approved exceptions to visible 3/2/1 availability must be explicit.

The decision document is currently available in the application working tree. The owner must reference its actual approved/merged revision and G05 decision table in the executable issue before authorization, following the staged approach recorded in the document.

## Exact plan changes

- Append one Task under SSG-E07, mapped Epic SSG-45. Stable ID SSG-R49 is free in all three input plans and the staged mapping. Its summary is “Implement physical coin acquisition and diminishing retry rewards”, priority High. It covers physical contact and optional paths, scheduled and probabilistic availability, durable counts and identities, duplicate prevention, anti-reroll commitment, replay, save migration/recovery, +10 scoring, XP, stars and actual spendable currency.
- Add seven prerequisites to R49. G05/SSG-46 supplies decisions, R17/SSG-47 supplies durable attempt/transaction state, R09/SSG-34 supplies versioned content and replay, R03/SSG-25 supplies score compatibility, R07/SSG-29 supplies optional-route balance, R44/SSG-44 supplies the supported contact/replay contract, and R18/SSG-48 supplies XP integration. These are incremental extensions of existing primitives.
- Add R49 as a direct prerequisite of R19/SSG-49 and R25/SSG-55. The shop's existing ordinary-play earning criterion must exercise the new currency source. R21/SSG-51 already inherits R49 through R19 → R20/SSG-50 → R21. Its sequential level/coin unlock implementation requires that inherited prerequisite. A redundant direct edge is unnecessary.
- Append coin-specific criteria to G05/SSG-46, R19/SSG-49, R25/SSG-55 and G06/SSG-56. Keep every earlier criterion, ID, priority and existing dependency.
- Apply identical changes to offline, extended and staged YAML. The staged plan remains identical to offline, and offline remains the Epic-prefix of extended.
- Refresh issue-index.md using actual mapped keys. R49 projects as SSG-65 only if no subsequent issue was allocated. Mapped E08 stays SSG-58 despite R49 appearing before it in YAML traversal. The full roadmap projects through SSG-96.
- Add nine graph edges and a supplemental REQ-ECON-007 derived from SSG-23 PD03. Keep all original requirement IDs. Update the coin trace row, G05/G06 human checklists, decision notes, README counts and adoption record.

R03 keeps interim P1 settlement until the G05-approved economy migration. It is not expanded into this spawn/retry implementation. Core recovery gates can therefore remain in their approved delivery order.

## Already imported Jira tickets

The staged ledger has 64 issue mappings and 117 dependency pairs. The scheduler's actual apply loop skips an existing mapped issue's description and acceptance criteria. Its link loop adds missing declared pairs. It does not rewrite old bodies. The following body updates require explicit Jira edits after owner authorization.

|Existing mapped issue|Stable ID|Required append|
|---|---|---|
|SSG-46|G05|The final appended criterion in staged YAML requires a signed-off PD03 rule table covering n, attempt lifecycle, claim/spawn cap, failed-flight settlement, randomness, legacy compensation and attainable economy budgets before R49 authorization.|
|SSG-49|R19|Append the final staged criterion requiring earned R49 currency on fresh and migrated zero-award saves. Include the appended description paragraph and R49 prerequisite in the issue's readable prerequisite list.|
|SSG-55|R25|Append the final staged criterion exercising pickup/avoidance, early and later spawn decisions, persistence/recovery, no reroll/duplicates and combined score/XP/star/shop/card outcomes. Include the appended description paragraph and prerequisite.|
|SSG-56|G06|Append the final staged owner criterion observing those cases on an actual build, including separate expected/observed wallet, attempt score, XP and stars.|

Use the exact appended acceptance strings from application-stage/plan.yaml when editing these tickets. Preserve the rest of each issue body and approved requirements. The extension adds no edits to the SSG-23 decision or its earlier gate record. R21's inherited dependency needs verification, with no required body change.

After applying, verify that the new R49 ticket blocks SSG-49 and SSG-55, and is blocked by SSG-46, SSG-47, SSG-34, SSG-25, SSG-29, SSG-44 and SSG-48. New ticket descriptions include the stable ID. Jira assigns the actual key.

## Safe incremental application commands

These commands are supplied for a future owner-authorized Jira import. They were not executed against Jira during this extension.

From codex-jira-level-b, pause the scheduled worker for the import and review the pending downstream issues. Keep R49 unapproved until its G05 rules and prerequisite merges are verified. Preserve the existing staging pair and ledger.

```sh
coin_backup_dir="planning/second-development-cycle/backup-before-r49-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$coin_backup_dir"
cp -p planning/second-development-cycle/application-stage/plan.yaml "$coin_backup_dir/plan.yaml"
cp -p planning/second-development-cycle/application-stage/plan.applied.json "$coin_backup_dir/plan.applied.json"
../.venv/bin/python -B orchestrator.py validate-plan planning/second-development-cycle/plan.offline.yaml
../.venv/bin/python -B orchestrator.py validate-plan planning/second-development-cycle/plan.extended.yaml
../.venv/bin/python -B orchestrator.py validate-plan planning/second-development-cycle/application-stage/plan.yaml
```

Inspect the staged ledger and live project for intervening imports or orphaned creation. The reviewed staged ledger SHA256 is `17771520a8365b6e63da1ea494985f65ec361b29ca4b3bc1867782744422b4de`. A later change calls for reconciliation. It must never be replaced by the original 20-issue ledger. No copy/restaging is required because the staged YAML is already updated.

After explicit authorization for Jira mutation, use the existing staged filename.

```sh
../.venv/bin/python -B orchestrator.py apply-plan planning/second-development-cycle/application-stage/plan.yaml --yes
../.venv/bin/python -B orchestrator.py audit-dependencies planning/second-development-cycle/application-stage/plan.yaml
```

Review the new actual Jira key in the evolved staging ledger. Apply the four explicit body/criteria amendments above through Jira after reviewing their current content. Confirm the audit reports OK for every expected pair. Its exit code alone does not establish that. Investigate any discrepancy before an explicitly authorized repair.

Expected clean-state import is one new Task and nine new links. Reapplying an intact successful ledger creates no further issues or links, but the remote-create/local-persist crash window still requires reconciliation if interrupted. Use apply-plan for the staged offline plan. Applying the extended filename with a fresh ledger would create the remaining roadmap and can recreate old issues.

## Validation performed

All three actual validate-plan CLI commands passed the repository schema and semantic validator. Independent comparisons found exactly one added stable ID and nine added dependency edges, with no removed edges, duplicate IDs, duplicate prerequisites, invalid references or cycles. All previous task objects outside G05/R19/R25/G06 are equal, original acceptance criteria on those four remain intact, and Epic metadata and prior task order are preserved. All 64 mapping entries and 117 recorded pairs remain byte-for-byte intact in the existing ledger.

An in-memory Jira adapter exercised the actual apply_plan function using a temporary copy of the 64-issue ledger. It created exactly one Task under SSG-45, projected SSG-65, and nine expected links. Reapplication added zero issues/links. No remote requests were made by the simulation, and the actual staging ledger was not modified.

Offline/staged now contain 65 total issues and 126 edges. Extended contains 96 total issues and 172 edges. The graph matches all declared extension edges, the requirement matrix and YAML resolve 73 IDs including new REQ-ECON-007, and the index preserves actual keys for all already-imported items. Application source, scheduler implementation and checkpoints were not changed. No Jira issue was created or updated.

## Jira synchronization completed 2026-12-03

Updated SSG-46/G05, SSG-55/R25 and SSG-56/G06 directly with additional coin decision and acceptance criteria. Preserved their original rich-text content, status, priority, labels and dependency links and verified each update by rereading it. All three remain To Do with codex-planned. R49 already exists as SSG-65.

The three YAML variants carry the same detailed criteria. The human checklist explicitly uses R25 automated probability evidence while the owner observes representative physical pickup, avoidance, failure, restart and purchase paths. The index now records R49’s actual Jira key. Other traceability, decision and graph records already cover the coin amendment.

All three scheduler validate-plan commands passed. The read-only live dependency audit reported OK for all 126 declared links, including R49 blockers, R49 to R25 and R25 to G06. No link changes were needed. The mapping ledger checksum remained unchanged. Retry indexing, counter lifecycle, claim caps, failure retention/settlement, spawning and legacy budget decisions remain pending owner approval at SSG-46.
