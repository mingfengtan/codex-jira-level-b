# Orbit Shot / SSG — requirements reconciliation and recovery plan

**Inputs:** `a_orignal_brief.md` (original owner request, O), `project_brief(1).md` (refined planning brief, B), `plan.yaml` (original execution plan, P). All were read in full. Source pointers below refer to section names and stable plan IDs, not assumptions about implemented code.

## Executive conclusion

The original request describes an approachable, engaging cross-platform physics game plus its supporting economy, content tools, monetization and eventual multiplayer. B deliberately converted it into a 10-level offline vertical slice and directed the planner to generate only P0/P1 (B §2, §5). P obeyed that instruction with four Epics and sixteen executable tasks, and narrowed the optional earned-coin shop out entirely (P E01/E04 and 011). Therefore the absence of P2+ functionality is a scope gap, not proof that the coding agent failed. Conversely, completed Jira tickets and passing tests are not evidence of product fidelity unless the original requirements were represented in the acceptance criteria and the actual app was exercised.

No current Flutter source, screenshots, test logs, device results or live Jira mapping were supplied for this comparison. The following is a requirements and plan audit, not a verified app defect report. The first proposed executable issue audits the running app and records actual defects; repair tickets must reuse verified features and avoid redundant implementation.

## Traceability and gap matrix

References: `SSG-008` etc. in the old plan column are **stable plan IDs**; expected Jira keys in the recovery column are forecasts conditional on the existing mapping and no other issue creation. See `issue-index.md` for exact plan dependencies.

| Original requirement (O section) | Treatment in B | Treatment in old P | Gap / disposition | Proposed closure (expected Jira keys) |
|---|---|---|---|---|
| Simple, fun, easy to start, long-term interest (Overall goal) | Product vision; measurable fun not defined | 10 levels, integration tests; no explicit owner playtest gate | Product acceptance absent; actual fun unverified | 21, 23–29; 37, 56 |
| Android, iOS, macOS; Flutter; Bazel optional; offline except possible stats (Overall goal, Dev env) | Flutter/Flame; no Bazel unless justified; offline MVP | 001–004, 016 scaffold, CI, release placeholders and conditional smoke evidence | Good scope coverage; availability/actual platform run unverified; analytics deferred, not mandatory | 21, 28–29, 66, 68–69 |
| Comprehensive unit, integration, performance, regression tests (Dev env) | §6 detailed quality goals | 003, 009, 016 plus tests per feature; only three initial replay fixtures in 009; platform checks conditional | Existing unit coverage may not prove real end-to-end interaction; baseline is not performance guarantee | 21, 27–29; per-feature regression, 37, 49, 56 |
| Git/Jira scheduling, review approval, Jira-key commit and linked PR (Coding assistant) | §7 Ready + label, explicit dependencies, human merge | Existing task workflow; 003 quality checks | Preserve original automation; add explicit product gates; never auto-approve | Every new executable issue; owner gates separate |
| Graph/path map with finished nodes green and score stars (Game content/UI) | §4.1 explicit green, best stars, progression | 015 distinguishes states and stars, but green not explicit in acceptance criteria | Color/product specificity weakened; actual layout unverified | 21, 24, 28–29 |
| Music on/off and free/paid themes (UI) | §4.1 separate sound/music, basic themes; premium deferred | 015 requires persisted toggles and two basic themes, not explicitly actual playback | Real audio behavior and theme application need evidence; paid themes scope gap | 26, 28–29, 62 |
| Bottom-to-top early levels, top target; advanced arbitrary/multiple targets (UI) | §4.2 all targets in an attempt; early position not explicit | 006, 010, 013 multi-target and progression; top-target teaching not explicit | Early onboarding and level placement lost as measurable requirements | 25, 27, 37 |
| Position only on bottom line, set direction, click Launch (Play/operations) | §4.2 accessible Launch button, default flight has no further input | 008 permits gesture launch **or** button | Significant behavior change: releasing a gesture may launch unintentionally even if old acceptance criteria pass | 23, 25, 28 |
| Win only when all required targets hit; otherwise fail (UI/Play) | §4.2 one launch and deterministic failure reasons | 006, 010, 012 explicitly covered | No confirmed missing feature; verify actual attempt loop and UI | 21, 25, 28 |
| Bounce block, fixed-angle reflection (UI/Items) | P1; collision normal conventions | 006, 010, 013 | Planned; verify rendering, geometry and real gameplay | 21, 25, 27 |
| Black hole attracts nearby and kills on contact; gravity attracts; anti-gravity repels (UI/Items) | §5 P2 deferred | Explicitly unsupported in 007, 010, 013 | Intentional scope exclusion | 31, 33–34, 37 |
| Adjustable-angle block (Items) | P2 | Explicitly unsupported | Intentional scope exclusion | 32, 43 |
| Light/heavy balls; four jet variants (Items) | §5 P2 with data-driven mass/thrust | P0 core has mass; no selectable variants | Entire equipment behavior absent from initial plan | 35–37, 41–43 |
| Earn coins; pre-level shop; buy with earned coins (Store/Items) | P1 optional earned-coin shop; P2 inventory | E01/011/E04 expressly omit shop/inventory transactions | Narrowed further during planning; no item economy | 39, 41–43, 49 |
| Equip allowed items before launch (Play/operations) | P2, permitted equipment in level format | 007 schema mentions objective fields, no operational equipment UI | Intentional deferral | 31, 43–44 |
| Levels prohibit items; counter cards waive restriction (Play/Items) | §5 P2 | Not implemented by scope | Intentional deferral | 39, 44 |
| Card slots unlock one by one, require level and coins, max 2 (Play) | §5 P2 | Absent | Intentional deferral; threshold/cost needs owner decision | 39, 40, 45 |
| Rare time-limited item grants one/two card slots (Play) | §5 future temporary effect | Absent | Deferred and ambiguous on expiry/cap; owner decision before code | 39, 46 |
| Life and other items (Items) | Economy decisions; life not explicitly specified as feature | Absent | Life behavior lost in planning; unspecified other items cannot be invented | 39, 41, 47; future catalog extension only |
| Rare seasonal mystery boxes with random items (UI); six gift tiers (Monetize) | §5 P2 free boxes, policy review for paid randomness | Absent | Scope gap; distinguish free events from paid purchase-linked rewards | 39, 48, 58, 60–61 |
| Coin pickup adds 10 score; speed/level/stars affect scoring (Scoring) | §4.3 configurable base/time/star thresholds | 010, 011, 013 | Core covered; formula/balance provisional; first-win currency-only rule added by B, not original | 21, 27, 39–40 |
| Player levels up at score threshold; subtract threshold; failure penalty; level+coins unlock cards (Leveling) | §4.3 failure floor; future XP clarification | 011 covers attempt score and map nodes, not persistent player XP | Important conceptual loss: unlocking a map node is not player leveling. Separate XP and lifetime best scores | 39–40, 45 |
| Real-money coin packs with larger bonus and gift tier (Store/Monetize) | P3 deferred | Explicitly excluded | Intentional deferral; pricing, validation, random reward policies open | 58–60, 64 |
| Subscription monthly coins and random item gifts; ads; paid themes (Monetize/UI) | P3 deferred | Explicitly excluded | Intentional deferral; privacy/age/entitlement and platform rules require approval | 58–64 |
| GUI manual level designer with preview/test/verify, auto-generate by options and difficulty/category (Level design tool) | P2 standalone GUI, bounded solution search | 007 CLI validator, 009 replay, 013 manual assets; no GUI/generator | CLI validation is not the requested designer; missing actual product tool | 51–55, 56 |
| Designer release integration or downloadable levels by subscription (Level design tool) | P4 downloads; offline bundle first | 004 placeholders; remote downloads excluded | Intentional deferral; choose bundled-only versus approved downloads | 55, 66–68 |
| Later m-v-n online contests; low-level starts, score/tool purchases, influence other balls (Online game) | P4 roadmap; server scope open | Excluded | Intentional deferral; not a requirement to add backend now | 71–75 |
| Online forbid cards affect all including buyer; incomplete rule fragment (Items/cards) | §5/§9 explicit open decision | Excluded | Do not invent unfinished rule; owner specifies symmetric effects and precedence | 71, 73 |
| App store release docs/interfaces now, actual release later (App store release process) | §8 placeholders | 004 documents placeholders; 016 no upload | Original asks preparation not live release; verify current docs and preserve human control | 21, 66, 68–69 |

## Delivery principles for the next cycle

1. Audit actual app on merged main before expanding. Write a traceability report and prioritized defects. If a proposed repair is already implemented, verify its criteria, attach evidence and avoid unnecessary code changes. If a larger missing feature is found, refine its Jira acceptance criteria or append a separately approved task; existing mapped descriptions are not auto-updated by apply-plan.
2. For every UI PR require usable screenshots or a short run record, exact steps, and an owner-playable demo where tools allow. Automated tests should assert observable behavior, not merely internal methods or weakened expectations. Capture unavailable device checks honestly.
3. Separate one-time level progress, attempt score, persistent XP, wallet, inventory and entitlement. Existing first-success coin policy and no-failure-coin-loss are provisional refinements, not original requirements; do not change balances silently. Owner approval is needed before changing economic rules.
4. Use finite, bounded deterministic solver witnesses rather than claiming unsolvability from a search failure. Preserve old level IDs, replay fixtures and save migrations.
5. Keep the offline product fully functional without accounts. Monetization, remote content and online contests introduce optional external dependencies only if separately approved. Plan does not authorize services, spend, production ads, random paid rewards, live deployment or store upload.
6. Stage approvals. Owner plays the app after P1 repair and again after advanced mechanics/economy/designer. Review after each player-facing PR rather than waiting for all Jira tickets to be Done. Use `[OWNER GATE]` issues as human-only dependencies; leave `codex-ready` off them and manually mark Done only when their listed criteria are met.

## Proposed milestone sizes

- P1 recovery: 8 new work items (7 agent-executable + 1 owner gate), one new Epic; expected SSG-21 through SSG-29. The audit is appended to existing E04 so SSG-21 can be executable.
- P2 mechanics: 7 work items + Epic, SSG-30–37.
- P2 economy: 11 work items (one owner gate) + Epic, SSG-38–49.
- P2 designer: 6 work items (one owner gate) + Epic, SSG-50–56.
- P3 monetization: 7 work items (two gates) + Epic, SSG-57–64.
- P4 content/release: 4 work items (two gates) + Epic, SSG-65–69. Release handoff can proceed for bundled-only content; optional download/monetization needs acceptance if included in a shipping candidate.
- P4 online: 5 work items (one gate) + Epic, SSG-70–75. Local/sandbox pilot only; no automatic deployment.

New offline plan: 32 work items, 4 new Epics, 36 new Jira issues (29 executable work items, 3 owner gates). Full plan: 48 work items, 7 new Epics, 55 new Jira issues (40 executable, 8 owner gates). All projected numbers are contingent on Jira allocation; preserve existing mapping. No Jira writes were performed for this analysis.
