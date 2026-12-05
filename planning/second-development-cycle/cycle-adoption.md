# Second-cycle acceptance revisions

> Historical record of the previous workflow. Current execution follows the [engineering policy](../../ENGINEERING-POLICY.md) and Cycle 2 plans.

The independent review found that an identifier in the trace matrix could coexist with a weak or missing acceptance criterion. The revised YAML assigns the following proofs to executable issues and owner gates. Owner decisions define parameters and approve outcomes. The cases below describe what the implementation and evidence must demonstrate.

|Original requirement or planning gap|How it can pass now in the revised cycle|
|---|---|
|A player starts at the bottom, aims, then presses Launch. Opening levels fly upward to a top target and later levels use arbitrary locations and multiple targets.|R02 and R07 require aim and positioning without launch on release, updated instructions, keyboard/accessible interaction, an opening top-target flight and a multi-target miss test. G02 requires novice play on the real build.|
|The map presents level paths and green completed nodes with stars.|R04 requires both fork routes from a fresh save and an upgraded save with a completed predecessor. R16 requires advanced lessons discoverable through the actual map with old progress retained.|
|Music, sounds and haptics can be turned on or off. Advanced objects should be recognizable, with optional 3D presentation.|R05 drives outputs from authoritative production events and verifies toggles, rebuilds and lifecycle. G02 checks audible and tactile behavior. G04 reviews recognizable fields and the approved presentation in playable levels.|
|Each coin adds ten points. Time and stars matter, and failed attempts have a penalty.|R03 requires a production +10 rule and validator coverage, compatible old replays and visible legacy bests. R07 owns calibrated star witnesses. G01 approves numeric outcomes and star derivation.|
|Player leveling uses score, subtracts consumed thresholds and supports card-slot eligibility.|R18 requires score-derived XP, visible level and threshold, multiple crossings, approved failure behavior and restart. G05 supplies numeric cases.|
|Earned coins let players buy and place the specified equipment before a game.|R19 requires an explicit catalogue of the original items, prices and exceptions. R20 checks actual ownership and placement through shared rules. R25/G06 require legitimate earnings and purchases on fresh and completed zero-award upgrade paths.|
|Counter cards waive eligible restrictions. Permanent slots unlock sequentially with level and coins, and rare temporary items grant timed capacity.|R21 requires actual counter acquisition/use, visible slot locks and a maximum of two permanent slots. R22 requires a real acquisition route plus tests for expiry, retry and reservation. G05 defines per-game use, temporary caps and stacking.|
|Life items and seasonal random boxes have actual acquisition and use.|R23/R24 require players to find and use these items through an approved route. G05 specifies what a life does and whether a seasonal box is found in-game or claimed. Unspecified other items stay in the decision record.|
|Advanced fields, capture, adjustable reflectors and all seven ball profiles must be playable.|R12–R16 require numeric and playable fixtures on the production route. R44 isolates fast-contact compatibility and avoids making owned equipment or GUI parity a prerequisite for earlier physics tasks.|
|An author can manually design, test, classify, generate and export validated levels, with replayable solvability evidence.|R42 introduces one production loader, R43 establishes common loadout rules, and R26–R30 verify legal witnesses, responsive search, parameter coverage, difficulty samples and artifact-to-map installation. G07 repeats the workflow as an author.|
|Subscribers receive monthly coins and random gifts, paid themes add choices, and larger packages add larger bonuses and higher box tiers.|R32–R34 exercise the actual catalogue, ordering, displayed versus awarded values, renewal/grants, premium entitlement and expiry. G08 approves values and refund behavior.|
|A subscriber can discover and play newly downloaded levels without an app upgrade.|R36 requires in-app pack discovery and use, restart offline, entitlement expiry and rollback. G17/R46 add authorization and operational checks for production configuration.|
|Online teams start at a low level, earn score, buy tools and buy shared forbid cards that also constrain the buyer.|G12 defines the starting tier and conflict rules. R37–R40 require a normal client flow that earns match score and buys a forbid card, applies the intended shared restriction and demonstrates opponent trajectory effects.|
|Physical usability, offline continuity and release readiness are observable separately from scripted tests.|G01 sets test budgets and reference devices. G02/G06 require exact-build results and genuine restart/offline paths. G14/R41/G15 form an offline candidate path. G16–G19 and R45–R48 distinguish sandbox/pilot acceptance from readiness of production-enabled features.|

## Disposition of independent findings

|Finding|Where to verify the correction|
|---|---|
|C1 — Human approval can fail open|The import runbook defines a fail-closed operator procedure with one eligible issue at a time, live graph checks and explicit owner records. The scheduler itself still lacks a mandatory human-gate predicate. Batch/unattended authorization of gated work requires separately approved enforcement.|
|H1 — Implicit cycles|R12/R13/R15 prove authored domain/game behavior. R20 owns persisted equipment and R27 owns editor parity.|
|H2 — No playable advanced route|R04/R16/R42 and G04 cover the map path, upgraded saves and bundled level identities.|
|H3 — Unreachable economy|G05, R17–R25 and G06 require a real earning path and concrete legacy-save outcomes.|
|H4 — Split rule/transaction authority|R43 owns policy validation. R17 owns the durable attempt and settlement lifecycle.|
|H5 — User-visible behavior implied|R07/R16/R18/R19/R22–R24 and G02/G06 cover direct player actions, catalogue, early and late level intent and visible progression.|
|H6 — Incompatible scoring promises|R03 owns invariant, compatibility and validator behavior. R07 handles calibration. G01 approves score/star interpretation with cash and XP kept distinct.|
|H7 — Sandbox ends at release|R41/G15 handle offline release preparation. G16–G18 and R45–R47 handle approved feature production preparation. R48/G19 verify the combined candidate.|
|H8 — Missing content loader seam|R42 precedes R09/R26/R30. R27–R30 use exported artifacts and declared stock.|
|H9 — Contest prototype can bypass the purchase rules|G12 and R37–R40 require low starts, earned score and player-visible forbid purchase with symmetric effects.|
|H10 — Qualitative acceptance substitutes|G01 defines pass criteria up front. G02/G06 require exact-build and device evidence with owner dispositions.|
|M1–M3 — Input, feedback and collision contracts|R02 adds instructions and accessible positioning. R05 owns feedback events. R44 tests the current limit before modifying contact resolution.|
|M4–M5 — Dependency and verification duplication|R26, R35, G10 and R37 remove unrelated waits. R01 repairs the existing harness. R08 verifies repaired behavior.|
|M6–M7 — Authoring quality and human/agent roles|R26–R30 and G07 add measurable search, cancellation and export checks. G02/G04/G06/G07/G13/G15/G19 own human and operational evidence.|
|M8–M9 — Economy edge cases and catalogue ladder|G05/G08 and R17/R21–R22/R31–R34 cover in-progress mutations, refund after spend, temporary expiry and relative package values.|
|L1–L2 — Evidence and stable-ID recovery|The trace now links revised issue IDs and corrects key scoring and tooling evidence. Each new Jira item carries its stable plan ID in its description. The index recalculates projections.|

The offline plan is the recommended initial scope after import authorization. The first executable issue is R01, projected SSG-21. Begin with the existing verification harness and recovered gameplay. G01 and G05 request decisions on values and thresholds. Those values are intentionally left to the owner rather than set in the YAML by this revision.

## Validation before the coin amendment

Both revised YAML files passed the repository schema and the actual `validate-plan` CLI. I compared the original Epic metadata and all task objects, checked that the original plan and ledger hashes matched the audited baseline, and verified all 20 existing IDs and 30 original links. Every previously proposed stable ID is retained. The offline plan is an exact Epic-prefix subset of extended. The offline plan contains 64 total issues with 117 dependencies, and the extended plan contains 95 total issues with 163 dependencies. The index matches creation order, the graph matches the 133 new edges in extended, all 72 requirement IDs resolve and all 19 owner gates have checklist entries.

The actual `apply_plan` function ran with an in-memory Jira adapter and a temporary copy of the original ledger. It created 44 offline issues, added 31 on upgrade to comprehensive and added zero on reapply. Every created blocker endpoint and projection matched the revised index. The first issue was R01, projected SSG-21. This check exercises serialized import and staged-ledger reuse. Jira allocation, site workflows and the operator approval checks are live controls outside the simulation.

No application/runtime changes were part of this planning revision. Native behavior and human acceptance remain work for the respective tickets and gates.

## SSG-23 coin amendment

R49 adds the approved physical pickup and diminishing retry schedule. G05 retains all unresolved operating choices. [Incremental changes, Jira update requirements and current validation](coin-acquisition-extension.md) supersede earlier counts and forecasts above.
