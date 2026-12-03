# Orbit Shot — follow-up brief: restore original product goals

Project key: SSG. Status: proposed incremental development; no production spend, live release, or automatic merge authorized. Keep original brief and P0/P1 execution plan as historical records. This brief governs new work only; it does not restart the completed cycle.

## Primary goal

Deliver an approachable and fun Flutter/Flame physics puzzle for Android, iOS and macOS. Restore the original requirements, first verifying the existing app, then incrementally expanding the offline gameplay. Maintain deterministic pure Dart simulation, local versioned content/saves, reproducible tests and human-controlled Jira/PR workflow. Do not introduce Bazel unless a demonstrated need is approved.

## Phase P1.1 — product fidelity and acceptance

- Audit the actual merged app against all original requirements; record tested commit, devices, screenshots, reproducible gaps and pass/fail evidence. Do not infer functionality merely from Jira Done.
- Main screen: visible connected level graph, green completed nodes with best stars, lock states, current coins and settings; functional local music/effects toggles and visibly distinct basic themes; accessible layouts for mobile and macOS.
- Game: independent bottom-line position and direction controls, explicit Launch action by default (drag release alone does not launch), readable targets/obstacles and feedback, one normal-ball flight per attempt, hit all required targets to win, documented failures and retry. Early target placement teaches bottom-to-top flight; later content progresses to arbitrary/multiple targets. Reuse already implemented behavior.
- Keep existing level IDs and player saves; replay and playtest all ten levels. Unit, widget, independent end-to-end and measured performance/device evidence; report unavailable checks. Target 60 FPS, do not claim measurements without running them.
- Human plays and accepts the repaired app before advanced implementation begins.

## Phase P2 — original offline feature set

### Mechanics and content
Add adjustable-angle reflectors, attractive gravity sources, repulsive anti-gravity sources, lethal attracting black holes, and selectable light/heavy balls. Add four jet types: light and strong non-stoppable until fuel exhausted; light and strong toggleable until fuel exhausted. Bound forces, use stable fixed-step events, document activation/direction and physics conventions, and preserve old levels. Provide tutorial and combination levels, each with a successful deterministic replay.

### Player progression and equipment
Keep attempt score, persistent player XP/level, lifetime best score/stars, coins and inventory separate. Coin pickup adds 10 attempt-score points. Owner approves level-dependent speed bonuses, XP thresholds and threshold subtraction/carryover, failure penalty, repeat rewards and economy before implementation. Existing first-win coin award and no coin loss on failure remain until explicitly changed.

Before a game, player may buy items with earned coins, select permitted balls and place permitted owned obstacles. Catalog includes normal/bounce and fixed/adjustable blocks, black holes, gravity and anti-gravity sources, light/heavy balls and all four jet variants, cards, life and extensible future types. Use atomic inventory/wallet transactions and versioned migrations. Restrictions enforced at domain level; counter card waives only eligible prohibition. Card slots unlock sequentially with player-level and coin requirements; maximum two permanent slots. Rare item grants temporary one/two-slot ability according to owner-approved duration and cap. Life behavior, item consumption/persistence, prices and temporary expiry must be specified by owner. Seasonal free mystery boxes award approved random items with tested probabilities and idempotent claims. No paid checkout in P2.

### GUI level designer
Desktop Flutter GUI shares production domain engine and level schema. Manual placement/editing, validation, playtest, replay recording, bounded cancellable solution search, parameter-driven generation and proposed categories/difficulty. A successful replay is required to label a candidate verified-solvable; unsuccessful finite search is not proof of impossibility. Export versioned validated local packs into the app's offline bundle/release workflow; retain backward compatibility and rollback. Owner demonstrates actual app features and editor workflow before P2 acceptance.

## Phase P3 — optional monetization, only after explicit owner gate

Plan sandbox/test-mode store adapters with verified transaction/entitlement handling, idempotency, restore/refund, privacy and age/platform policy review. Original goals: coin packs with larger-package extra coins and wood/stone/bronze/silver/gold/diamond gifts, subscriptions with monthly coins and random item gifts, ads and extra paid themes. Owner approves economics, disclosures, randomized paid rewards, costs, policy, network/backend exceptions and supported platform behavior before SDK integration. No production purchases, ads or accounts automatically; preserve offline free gameplay.

## Phase P4 — optional downloads, release, and later online contests

- Level-pack downloads are optional and require approval of hosting, authenticity/version, subscription entitlement, offline fallback, atomic installation/rollback and cache rules. Bundled-only release remains an option. Update cross-platform release docs, platform-specific build/test and owner-operated signing/store submission; actual publication outside scheduler.
- Later m-v-n contest prototype: both sides begin at approved low level and earn match score to buy tools; tools affect other balls; forbid cards apply to all affected users including purchaser. The unfinished multiple-user card rule must be explicitly resolved. Owner approves contest rules, authority, networking/latency, fairness, identity/privacy, cost and any backend exception. Implement local rules before network sandbox; preserve offline mode. No production server/deployment by automatic agent.

## Engineering and delivery contract

- Keep prior plan IDs and mapping. Every new work item must have concrete acceptance criteria and explicit prerequisite IDs. Run focused and full applicable tests, including replay regression, before each PR; supply test commands and evidence. Never weaken tests just to pass CI.
- Respect AGENTS.md, git worktrees, Jira key in commit, linked draft PR, human approval and merge. Jira Done requires completed acceptance, not merely Agent A or B finishing. Review real features as they land; use product acceptance gates after P1 and P2.
- All new tickets start unapproved; only approved executable tasks get Ready AND codex-ready. Owner decision/acceptance tickets must not get that label. Dependencies on owner gates are intentionally blocking. Human records decisions and marks gate Done after evidence/approval. Never invent ambiguous product rules or treat a no-go as approval.
- Apply the incremental YAML with existing plan.applied.json under the original plan.yaml filename. Do not call initial P0/P1 planner/bootstrap for this extension. No existing ticket or checkpoint deletion.
