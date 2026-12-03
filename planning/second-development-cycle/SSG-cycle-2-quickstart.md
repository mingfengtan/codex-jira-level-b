# SSG — Cycle 2 quick start

**Decision:** Adopt the latest revised offline plan. Keep monetization, downloads, online play and store submission for later. No additional AI planning pass is needed to start the first ticket.

Use the revised files from your two-model planning exercise, not the older ChatGPT proposal. The independent review records an earlier draft; `cycle-adoption.md` records the subsequent corrections. The YAML contains the detailed technical requirements and must remain intact.

## 1. Before starting

- [ ] Pause cron/automatic scheduler invocations. Ensure there is no active coding or review job.
- [ ] Confirm Jira still has the original SSG-1–20 baseline and no previously imported Cycle 2 issues. If any Cycle 2 issues exist, reconcile them with their existing staging ledger before applying anything.
- [ ] Confirm original `plan.applied.json` contains all 20 mapped IDs. Original 16 executable issues should be Done and their PRs merged; Epics need not be Done.
- [ ] Audit the original dependency graph (30 links) and inspect the output.
- [ ] Use the revised `plan.offline.yaml`: 44 new issues = 33 coding tasks + 7 human gates + 4 Epics.

## 2. Import once, without overwriting Cycle 1

Run from the scheduler directory, with its usual Python environment activated. These paths assume you keep the revised planning files in `planning/second-development-cycle/`, as Model A's README specifies. Place the uploaded revised offline YAML there as `plan.offline.yaml`.

```sh
python3 orchestrator.py status
python3 orchestrator.py review-status
python3 orchestrator.py audit-dependencies plan.yaml
jq '.issues | length' plan.applied.json
```

Check the output before continuing. Use the following setup only for a new import. If staging already exists, back it up and preserve/reconcile its mapping rather than reseeding it.

```sh
BACKUP="cycle2-backup-$(date +%Y%m%d-%H%M%S)"
mkdir "$BACKUP"
cp plan.yaml plan.applied.json "$BACKUP/"
STAGE=planning/second-development-cycle/application-stage
mkdir -p "$STAGE"
cp -n plan.applied.json "$STAGE/plan.applied.json"
cp -n planning/second-development-cycle/plan.offline.yaml "$STAGE/plan.yaml"
python3 orchestrator.py validate-plan "$STAGE/plan.yaml"
```

On a fresh staging directory, check that the staged mapping matches the original:

```sh
diff -u plan.applied.json "$STAGE/plan.applied.json"
```

No differences are expected at this point. Confirm staged YAML is the revised offline plan and that no Cycle 2 Jira tickets have been orphaned by an interrupted import. Then authorize Jira creation:

```sh
python3 orchestrator.py apply-plan "$STAGE/plan.yaml" --yes
python3 orchestrator.py audit-dependencies "$STAGE/plan.yaml"
```

- [ ] Inspect every reported dependency: expect `OK` for all 117 declared links. A zero exit code alone is not sufficient.
- [ ] Confirm 64 mapped issues total (20 original + 44 new), and inspect Jira titles, acceptance criteria, types and assignments. Verify all new work is unapproved.
- [ ] Check actual issue keys. Numbers below are forecasts; stable R/G IDs identify the tasks even if Jira allocates different numbers.

```sh
jq '.issues | length' "$STAGE/plan.applied.json"
jq -r '.issues["SSG-R01"]' "$STAGE/plan.applied.json"
```

If the import is interrupted, do not blindly reapply. Jira can create an issue before the local ledger records it. Locate any orphan by its `Stable plan ID` description, reconcile the existing staging ledger and inspect links before resuming. If links are missing/reversed, inspect the audit and use `audit-dependencies "$STAGE/plan.yaml" --fix --yes` only after confirming the intended corrections; audit again. Reuse this staging pair for all subsequent extensions. Do not run `plan` or `bootstrap` to regenerate the YAML.

## 3. Your normal workflow

The critical independent-review finding remains a scheduler limitation: it trusts the links and Done categories that Jira returns. A missing link, a rejected gate in a Done category or a mistakenly labelled gate can allow unauthorized work. The revised plan provides a manual procedure, not a software fix.

Before approving each coding issue:

- [ ] Confirm its stable ID and mapped Jira key; audit the staged plan and inspect relevant live links and their direction. Verify all upstream human gates have affirmative approval evidence, and all code prerequisites are Done with their PRs merged.
- [ ] Ensure this is the only eligible coding issue; inspect outstanding recovery jobs too. Add approved rule examples to the Jira description or committed application documentation accessible in Codex worktrees.
- [ ] Set **Ready + codex-ready** only for that coding issue. Never label a G issue or Epic.
- [ ] Preview the job and confirm it is the intended one.

```sh
python3 orchestrator.py once --dry-run
python3 orchestrator.py once
```

When the draft PR is created, use the actual key (first example SSG-21):

```sh
python3 orchestrator.py review-run --issue-key SSG-21
```

Inspect review results and CI, play the changed behavior where applicable, then manually approve/merge the PR and mark Jira Done. A human gate has no coding run: record affirmative owner approval and evidence, then mark it Done. Rejected, deferred or unverified mandatory scope remains blocking. Do not run gated work unattended or bulk-approve tasks until an independent Jira/scheduler control enforces the gates.

## 4. Start here: recover the existing game

Follow this suggested serial order. It respects the revised YAML graph; the scheduler's merge gate should also remain enabled. Skip Epics (SSG-22, 32, 45, 58). Numbers assume the original 20 issue allocations remain the baseline.

| Order | Jira forecast | Stable ID | What happens | Who |
|---:|---|---|---|---|
| 1 | SSG-21 | R01 | Repair test harness setup/teardown; record reproducible baseline | Codex |
| 2 | SSG-23 | G01 | Approve presentation, scoring and testing policy | You |
| 3 | SSG-24 | R02 | Position, aim, then explicit Launch; no release-to-fire | Codex |
| 4 | SSG-25 | R03 | Correct 25 to 10 points per coin; preserve prior records | Codex |
| 5 | SSG-26 | R04 | Branching map, green completed nodes and scores | Codex |
| 6 | SSG-27 | R05 | Real music, sound effects and haptics | Codex |
| 7 | SSG-28 | R06 | Readable visuals, controls and tutorial | Codex |
| 8 | SSG-29 | R07 | Retune ten levels and star thresholds | Codex |
| 9 | SSG-30 | R08 | Verify repaired core on available native platforms | Codex |
| 10 | SSG-31 | G02 | Play the exact repaired build; accept or reject | You |

### What you decide at SSG-23 (G01)

Only these initial choices are required now, after R01. Read PD01–PD04 and PD16 in `product-decisions.md`.

| Decision | Suggested direction, not approved defaults |
|---|---|
| Visual style | 3D-inspired shading/sprites, keep 2D physics. Choose examples. |
| Title, audience, audio | Keep SSG working title; approve licensed bundled music/effects and appropriate haptics. |
| Map | Clarify whether green means completed successfully or merely attempted. |
| Coin rewards | Decide first-win vs persistent per-coin claims vs repeat awards. Preserve current award history; decide explicit legacy policy. R03 does not backfill currency. |
| Scoring | +10 per coin is mandatory; provide numeric completion/time/failure/star examples and legacy best policy. Preserve historical bests with version labels as proposed. |
| Acceptance | Pick reference devices, novice attempt/time limits, frame budget and accessibility checks; decide which unavailable checks block acceptance. |

Record your actual choices and numeric examples in Jira or versioned app docs before approving dependents. You can have Codex propose specific values and examples for you to approve, but do not treat proposals as approved rules. Do not decide the entire economy or online service design now.

### What you check at SSG-31 (G02)

Use the agreed G01 matrix on the exact build: bottom-to-top opening, independent aim/Launch, both branches, +10 scoring, stars, actual sound/haptics and toggles, fail/retry, supported input modes, physical-device checks, real quit/relaunch offline, accessibility and frame measurements. A novice should play without solution coordinates, within the agreed limits. Attach device, build revision, observed result, evidence and owner disposition. Do not accept based solely on CI. If a mandatory check is unavailable, leave its scope open or explicitly approve a narrower scope.

## 5. Later offline milestones (do not authorize in advance)

Each line is a recommended serial order, not a new dependency specification. The exact YAML prerequisites control eligibility. Jira numbers can differ from creation order.

**Advanced physics — G03 to G04**

SSG-33 (G03, approve physics rules) → 43 (R42, shared content loader) → 34 (R09, schema/replay) → 44 (R44, fast contact limits) → 35 (R10, field forces) → 36 (R11, black holes) → 37 (R12, adjustable reflectors) → 38 (R13, ball mass profiles) → 39 (R14, continuous jets) → 40 (R15, stoppable jets) → 41 (R16, advanced levels) → 42 (G04, accept playable advanced physics).

**Economy — G05 to G06**

SSG-46 (G05, approve economy rules) → 47 (R17, durable transactions) → 48 (R18, XP/leveling) → 57 (R43, shared loadout rules) → 49 (R19, shop) → 50 (R20, equipment) → 51 (R21, cards and permanent slots) → 54 (R24, seasonal rewards) → 52 (R22, temporary slots) → 53 (R23, life items) → 55 (R25, integrated tests) → 56 (G06, accept offline game).

**Designer — G07**

SSG-59 (R26, GUI authoring) → 60 (R27, shared playtesting) → 61 (R28, solution search) → 62 (R29, generation and difficulty) → 63 (R30, export/install) → 64 (G07, accept designer).

## 6. Seven human gates at a glance

| Gate | Forecast | Your responsibility |
|---|---|---|
| G01 | SSG-23 | Presentation, coin/score policy, measurable test criteria (PD01–04, PD16). |
| G02 | SSG-31 | Real repaired-game playtesting and evidence. |
| G03 | SSG-33 | Approve numeric mass, force, capture, jet, angle and contact-order rules (PD05). |
| G04 | SSG-42 | Play advanced levels through the map on fresh/upgraded saves; verify approved physics and controls. |
| G05 | SSG-46 | Approve XP, prices, inventory, card slots, life and seasonal reward rules, including fresh/legacy earning paths (PD03, PD06–11, PD17). |
| G06 | SSG-56 | Earn coins legitimately, buy/equip items and both permanent slots, verify rewards and restart offline on fresh and completed-zero-award upgraded saves. |
| G07 | SSG-64 | Author, generate, solve, export/install and play levels using real shared game rules; verify search cancellation and difficulty. |

Use `human-acceptance-checklist.md` for the exact gate criteria, not just these summaries. Owner decision record: gate ID / actual Jira key / date / build or rule revision / device / expected vs observed / evidence / approved values or scope exceptions / affirmative acceptance or rejection.

## 7. Keep for later

Only the extended plan includes monetization, remote packs, online contests and release preparation. It adds 31 more issues after the offline 44, using the same staged plan and mapping. Offline candidate preparation is G14 → R41 → G15, in the extended YAML, and does not require commercial or multiplayer acceptance. Do not authorize external services or real spending just by importing the roadmap.

## What was checked for this guide

Both revised YAMLs passed the actual `validate-plan` command from the archived integration-guards scheduler. The original 20 plan objects are preserved, all IDs are unique, references resolve, and the graphs are acyclic. Offline is an exact Epic-prefix of extended. Counts: offline 64 cumulative issues and 117 edges; extended 95 and 163. Model A's adoption report additionally records an in-memory staged import and reapply test. No new live Jira queries, imports, source edits, native playtests or scheduler changes were performed for this guide. Actual Jira keys and the local installed scheduler must still be checked. The manual gate limitation remains open for unattended processing.
