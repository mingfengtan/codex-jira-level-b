# Proposed Jira issue index

Keys for mapped items below are taken from application-stage/plan.applied.json. Unmapped keys are projections assuming SSG-64 remains the highest allocated key and no concurrent creation. The staged offline import adds only R49, projected SSG-65. Extended-only imports follow afterward. Stable IDs are authoritative plan references. Row order follows YAML traversal, so existing mapped keys can appear out of numeric order.

|Actual or projected key|Stable ID|Epic|Summary|Priority|Prerequisites|Requirements|Classification|
|---|---|---|---|---|---|---|---|
|SSG-21|SSG-R01|SSG-E04|Make product evidence and acceptance reproducible|Highest|SSG-016|REQ-FLOW-001 REQ-FLOW-002 REQ-FLOW-003 REQ-FLOW-004 REQ-FLOW-005 REQ-FLOW-006 REQ-FLOW-007 REQ-PRODUCT-001 REQ-QUALITY-001 REQ-QUALITY-002 REQ-QUALITY-003|Codex-executable|
|SSG-22|SSG-E05|SSG-E05|P1 recovery and product acceptance|—|—|REQ-PLAY-001 REQ-PLAY-002 REQ-PLAY-003 REQ-PLAY-004 REQ-PLAY-005 REQ-PLAY-006 REQ-PLAY-007 REQ-PRODUCT-001 REQ-PRODUCT-002 REQ-QUALITY-003 REQ-QUALITY-005 REQ-SCORE-001 REQ-SCORE-002 REQ-SCORE-003 REQ-UI-001 REQ-UI-002 REQ-UI-003 REQ-UI-005 REQ-UI-006|Epic|
|SSG-23|SSG-G01|SSG-E05|[HUMAN ONLY] Approve recovery presentation and scoring policy|Highest|SSG-R01|REQ-PRODUCT-001 REQ-SCORE-002 REQ-SCORE-003 REQ-UI-005|Human-only|
|SSG-24|SSG-R02|SSG-E05|Separate bottom-line placement, aim and explicit Launch|Highest|SSG-R01, SSG-008|REQ-PLAY-001 REQ-PLAY-002 REQ-PLAY-003|Codex-executable|
|SSG-25|SSG-R03|SSG-E05|Restore ten-point coin scoring without losing player records|Highest|SSG-R01, SSG-G01, SSG-011|REQ-SCORE-001 REQ-SCORE-002 REQ-SCORE-003|Codex-executable|
|SSG-26|SSG-R04|SSG-E05|Deliver branching map, green completion and score display|High|SSG-R01, SSG-015|REQ-UI-001 REQ-UI-002|Codex-executable|
|SSG-27|SSG-R05|SSG-E05|Connect music, event sounds and haptics to settings|High|SSG-R02, SSG-G01, SSG-015|REQ-UI-003 REQ-UI-006|Codex-executable|
|SSG-28|SSG-R06|SSG-E05|Improve readable gameplay and teach the launch loop|High|SSG-R02, SSG-G01|REQ-PLAY-007 REQ-PRODUCT-001 REQ-QUALITY-005 REQ-UI-005|Codex-executable|
|SSG-29|SSG-R07|SSG-E05|Retune the campaign through measured playtesting|High|SSG-R02, SSG-R03, SSG-R04, SSG-R06, SSG-013|REQ-PLAY-004 REQ-PLAY-005 REQ-PLAY-006 REQ-PLAY-007|Codex-executable|
|SSG-30|SSG-R08|SSG-E05|Verify repaired core on native platforms|Highest|SSG-R03, SSG-R04, SSG-R05, SSG-R07|REQ-PRODUCT-002 REQ-QUALITY-003 REQ-QUALITY-005|Codex-executable|
|SSG-31|SSG-G02|SSG-E05|[HUMAN ONLY] Accept repaired core gameplay|Highest|SSG-R08|REQ-PLAY-001 REQ-PRODUCT-001 REQ-QUALITY-005|Human-only|
|SSG-32|SSG-E06|SSG-E06|P2A advanced physics and ball mechanics|—|—|REQ-DESIGN-001 REQ-DESIGN-002 REQ-DESIGN-006 REQ-ECON-003 REQ-PHYS-001 REQ-PHYS-002 REQ-PHYS-003 REQ-PHYS-004 REQ-PHYS-005 REQ-PHYS-006 REQ-PHYS-007 REQ-PHYS-008 REQ-PHYS-009 REQ-PHYS-010 REQ-PHYS-011 REQ-PLAY-005 REQ-PLAY-007 REQ-PRODUCT-001 REQ-PRODUCT-003 REQ-QUALITY-004|Epic|
|SSG-33|SSG-G03|SSG-E06|[HUMAN ONLY] Approve physics semantics and limits|Highest|SSG-G02|REQ-PHYS-003 REQ-PHYS-004 REQ-PHYS-007 REQ-PHYS-008|Human-only|
|SSG-34|SSG-R09|SSG-E06|Extend versioned level definitions and replay inputs|High|SSG-G03, SSG-R42, SSG-007|REQ-DESIGN-002 REQ-ECON-003 REQ-QUALITY-004|Codex-executable|
|SSG-35|SSG-R10|SSG-E06|Add bounded field forces and swept contacts|High|SSG-R44, SSG-005|REQ-PHYS-005 REQ-PHYS-006 REQ-QUALITY-004|Codex-executable|
|SSG-36|SSG-R11|SSG-E06|Add black-hole attraction and capture|High|SSG-R10|REQ-PHYS-004|Codex-executable|
|SSG-37|SSG-R12|SSG-E06|Add adjustable reflector control|High|SSG-R09, SSG-R44, SSG-R02|REQ-PHYS-001 REQ-PHYS-002 REQ-PHYS-003|Codex-executable|
|SSG-38|SSG-R13|SSG-E06|Add normal, light and heavy ball profiles|High|SSG-R10|REQ-PHYS-007|Codex-executable|
|SSG-39|SSG-R14|SSG-E06|Add continuous light and strong jet balls|High|SSG-R13|REQ-PHYS-008 REQ-PHYS-009|Codex-executable|
|SSG-40|SSG-R15|SSG-E06|Add stoppable light and strong jet controls|High|SSG-R14|REQ-PHYS-010 REQ-PHYS-011|Codex-executable|
|SSG-41|SSG-R16|SSG-E06|Author advanced tutorials and physics baselines|High|SSG-R11, SSG-R12, SSG-R15, SSG-R07, SSG-R42|REQ-PLAY-005 REQ-PLAY-007 REQ-PRODUCT-001 REQ-QUALITY-004|Codex-executable|
|SSG-42|SSG-G04|SSG-E06|[HUMAN ONLY] Accept advanced physics and controls|Highest|SSG-R16|REQ-PHYS-003 REQ-PHYS-004 REQ-PHYS-011|Human-only|
|SSG-43|SSG-R42|SSG-E06|Share validated content loading across game and tools|High|SSG-G02, SSG-007|REQ-DESIGN-001 REQ-DESIGN-002 REQ-DESIGN-006 REQ-PRODUCT-003|Codex-executable|
|SSG-44|SSG-R44|SSG-E06|Prove and address high-speed contact limits|High|SSG-R09, SSG-006, SSG-R05|REQ-PHYS-001 REQ-PHYS-002 REQ-PLAY-005 REQ-QUALITY-004|Codex-executable|
|SSG-45|SSG-E07|SSG-E07|P2B progression, earned economy and equipment|—|—|REQ-CARD-001 REQ-CARD-002 REQ-CARD-003 REQ-CARD-004 REQ-CARD-005 REQ-CARD-006 REQ-DESIGN-002 REQ-ECON-001 REQ-ECON-002 REQ-ECON-003 REQ-ECON-004 REQ-ECON-005 REQ-ECON-006 REQ-ECON-007 REQ-PHYS-003 REQ-PLAY-007 REQ-PRODUCT-001 REQ-QUALITY-003 REQ-QUALITY-004 REQ-SCORE-001 REQ-SCORE-002 REQ-SCORE-003 REQ-SCORE-004|Epic|
|SSG-46|SSG-G05|SSG-E07|[HUMAN ONLY] Approve economy, XP, items and card rules|Highest|SSG-G02|REQ-CARD-006 REQ-ECON-004 REQ-ECON-005 REQ-SCORE-004|Human-only|
|SSG-47|SSG-R17|SSG-E07|Add compatible transactional player and inventory state|High|SSG-G05, SSG-014|REQ-ECON-001 REQ-ECON-003 REQ-SCORE-004|Codex-executable|
|SSG-48|SSG-R18|SSG-E07|Implement XP thresholds and failure penalties|High|SSG-R17|REQ-SCORE-003 REQ-SCORE-004|Codex-executable|
|SSG-49|SSG-R19|SSG-E07|Build earned-coin shop before level entry|High|SSG-R17, SSG-R18, SSG-R43, SSG-R49|REQ-ECON-001 REQ-ECON-002 REQ-ECON-003|Codex-executable|
|SSG-50|SSG-R20|SSG-E07|Enable equipment selection and prelaunch placement|High|SSG-R19, SSG-G04, SSG-R43|REQ-ECON-003 REQ-PHYS-003|Codex-executable|
|SSG-51|SSG-R21|SSG-E07|Add restrictions, counter cards and permanent slots|High|SSG-R20, SSG-R18|REQ-CARD-001 REQ-CARD-002 REQ-CARD-003 REQ-CARD-004 REQ-CARD-005|Codex-executable|
|SSG-52|SSG-R22|SSG-E07|Add rare temporary card capacity effects|High|SSG-R21, SSG-R24|REQ-CARD-006|Codex-executable|
|SSG-53|SSG-R23|SSG-E07|Add approved life items and retry semantics|High|SSG-R19, SSG-G05|REQ-ECON-004|Codex-executable|
|SSG-54|SSG-R24|SSG-E07|Add free seasonal rewards and mystery boxes|High|SSG-R17, SSG-G05|REQ-ECON-005 REQ-ECON-006|Codex-executable|
|SSG-55|SSG-R25|SSG-E07|Verify integrated economy and complete offline play|Highest|SSG-R18, SSG-R20, SSG-R21, SSG-R22, SSG-R23, SSG-R24, SSG-R49|REQ-CARD-006 REQ-ECON-003 REQ-QUALITY-003 REQ-SCORE-004|Codex-executable|
|SSG-56|SSG-G06|SSG-E07|[HUMAN ONLY] Accept complete offline game and economy|Highest|SSG-R25|REQ-ECON-003 REQ-PRODUCT-001 REQ-SCORE-004|Human-only|
|SSG-57|SSG-R43|SSG-E07|Share level restrictions and loadout validation|High|SSG-G05, SSG-R09|REQ-CARD-001 REQ-CARD-002 REQ-DESIGN-002 REQ-ECON-003|Codex-executable|
|SSG-65 (projected)|SSG-R49|SSG-E07|Implement physical coin acquisition and diminishing retry rewards|High|SSG-G05, SSG-R17, SSG-R09, SSG-R03, SSG-R07, SSG-R44, SSG-R18|REQ-ECON-001 REQ-ECON-007 REQ-PLAY-007 REQ-QUALITY-003 REQ-QUALITY-004 REQ-SCORE-001 REQ-SCORE-002 REQ-SCORE-004|Codex-executable|
|SSG-58|SSG-E08|SSG-E08|P2C level designer and content production|—|—|REQ-DESIGN-001 REQ-DESIGN-002 REQ-DESIGN-003 REQ-DESIGN-004 REQ-DESIGN-005 REQ-DESIGN-006 REQ-QUALITY-004 REQ-RELEASE-001|Epic|
|SSG-59|SSG-R26|SSG-E08|Build desktop GUI authoring and validated save/export|High|SSG-R42, SSG-R09, SSG-R43|REQ-DESIGN-001 REQ-DESIGN-002|Codex-executable|
|SSG-60|SSG-R27|SSG-E08|Share interactive playtesting and timed replays|High|SSG-R26, SSG-R15, SSG-R21, SSG-G04|REQ-DESIGN-002 REQ-DESIGN-005 REQ-QUALITY-004|Codex-executable|
|SSG-61|SSG-R28|SSG-E08|Add bounded solvability search with replay witnesses|High|SSG-R27|REQ-DESIGN-005|Codex-executable|
|SSG-62|SSG-R29|SSG-E08|Generate levels from parameters and classify difficulty|High|SSG-R28|REQ-DESIGN-003 REQ-DESIGN-004|Codex-executable|
|SSG-63|SSG-R30|SSG-E08|Package validated content for local release handoff|High|SSG-R29, SSG-R42|REQ-DESIGN-006 REQ-RELEASE-001|Codex-executable|
|SSG-64|SSG-G07|SSG-E08|[HUMAN ONLY] Accept GUI designer and generated content|Highest|SSG-R30|REQ-DESIGN-001 REQ-DESIGN-004 REQ-DESIGN-005|Human-only|
|SSG-66 (projected)|SSG-E09|SSG-E09|P3 monetization and entitlement lifecycle|—|—|REQ-COMM-001 REQ-COMM-002 REQ-COMM-003 REQ-COMM-004 REQ-COMM-005 REQ-UI-004|Epic|
|SSG-67 (projected)|SSG-G08|SSG-E09|[HUMAN ONLY] Authorize monetization and service boundaries|Highest|SSG-G06|REQ-COMM-001 REQ-COMM-002 REQ-COMM-003 REQ-COMM-004 REQ-COMM-005 REQ-UI-004|Human-only|
|SSG-68 (projected)|SSG-R31|SSG-E09|Implement sandbox purchases and entitlement ledger|High|SSG-G08, SSG-R17|REQ-COMM-001 REQ-COMM-003|Codex-executable|
|SSG-69 (projected)|SSG-R32|SSG-E09|Add coin packs, bonus coins and six gift tiers|High|SSG-R31, SSG-R24|REQ-COMM-001 REQ-COMM-002|Codex-executable|
|SSG-70 (projected)|SSG-R33|SSG-E09|Add subscriptions and monthly rewards|High|SSG-R31, SSG-R24|REQ-COMM-003 REQ-COMM-004|Codex-executable|
|SSG-71 (projected)|SSG-R34|SSG-E09|Add premium themes and entitlement feedback|High|SSG-R31, SSG-R05|REQ-UI-004|Codex-executable|
|SSG-72 (projected)|SSG-R35|SSG-E09|Integrate approved test advertising and privacy controls|High|SSG-G08, SSG-R17|REQ-COMM-005|Codex-executable|
|SSG-73 (projected)|SSG-G09|SSG-E09|[HUMAN ONLY] Accept sandbox monetization|Highest|SSG-R32, SSG-R33, SSG-R34, SSG-R35|REQ-COMM-001 REQ-COMM-004 REQ-COMM-005|Human-only|
|SSG-74 (projected)|SSG-G16|SSG-E09|[HUMAN ONLY] Authorize commercial production preparation|Highest|SSG-G09|REQ-COMM-001 REQ-COMM-002 REQ-COMM-003 REQ-COMM-004 REQ-COMM-005 REQ-UI-004|Human-only|
|SSG-75 (projected)|SSG-R45|SSG-E09|Prepare commercial adapters for an authorized candidate|High|SSG-G16|REQ-COMM-001 REQ-COMM-002 REQ-COMM-003 REQ-COMM-004 REQ-COMM-005 REQ-UI-004|Codex-executable|
|SSG-76 (projected)|SSG-E10|SSG-E10|P4 downloadable content|—|—|REQ-DESIGN-006 REQ-PRODUCT-003|Epic|
|SSG-77 (projected)|SSG-G10|SSG-E10|[HUMAN ONLY] Authorize remote packs and content operations|Highest|SSG-G07, SSG-R33|REQ-DESIGN-006|Human-only|
|SSG-78 (projected)|SSG-R36|SSG-E10|Add authenticated downloads and offline pack cache|High|SSG-G10, SSG-R30, SSG-R33|REQ-DESIGN-006|Codex-executable|
|SSG-79 (projected)|SSG-G11|SSG-E10|[HUMAN ONLY] Accept downloadable content lifecycle|Highest|SSG-R36|REQ-DESIGN-006|Human-only|
|SSG-80 (projected)|SSG-G17|SSG-E10|[HUMAN ONLY] Authorize remote pack production preparation|Highest|SSG-G11|REQ-DESIGN-006 REQ-PRODUCT-003|Human-only|
|SSG-81 (projected)|SSG-R46|SSG-E10|Prepare authorized pack promotion and rollback|High|SSG-G17|REQ-DESIGN-006 REQ-PRODUCT-003|Codex-executable|
|SSG-82 (projected)|SSG-E11|SSG-E11|P4 online contests and shared rules|—|—|REQ-ONLINE-001 REQ-ONLINE-002 REQ-ONLINE-003 REQ-ONLINE-004 REQ-ONLINE-005 REQ-PRODUCT-003 REQ-QUALITY-003|Epic|
|SSG-83 (projected)|SSG-G12|SSG-E11|[HUMAN ONLY] Authorize m-v-n rules and online architecture|Highest|SSG-G06|REQ-ONLINE-001 REQ-ONLINE-002 REQ-ONLINE-003 REQ-ONLINE-004 REQ-ONLINE-005|Human-only|
|SSG-84 (projected)|SSG-R37|SSG-E11|Build deterministic local team contest rules|High|SSG-G12, SSG-R09, SSG-R15|REQ-ONLINE-001 REQ-ONLINE-002|Codex-executable|
|SSG-85 (projected)|SSG-R38|SSG-E11|Add symmetric prohibitions and trajectory tools|High|SSG-R37, SSG-R21|REQ-ONLINE-003 REQ-ONLINE-004 REQ-ONLINE-005|Codex-executable|
|SSG-86 (projected)|SSG-R39|SSG-E11|Add authorized lobby and authoritative match transport|High|SSG-R38, SSG-G12|REQ-ONLINE-001 REQ-PRODUCT-003|Codex-executable|
|SSG-87 (projected)|SSG-R40|SSG-E11|Verify online contest pilot|High|SSG-R39|REQ-ONLINE-001 REQ-ONLINE-004 REQ-QUALITY-003|Codex-executable|
|SSG-88 (projected)|SSG-G13|SSG-E11|[HUMAN ONLY] Accept multiplayer pilot|Highest|SSG-R40|REQ-ONLINE-001 REQ-ONLINE-005|Human-only|
|SSG-89 (projected)|SSG-G18|SSG-E11|[HUMAN ONLY] Authorize contest production preparation|Highest|SSG-G13|REQ-ONLINE-001 REQ-ONLINE-003 REQ-ONLINE-004 REQ-PRODUCT-003|Human-only|
|SSG-90 (projected)|SSG-R47|SSG-E11|Prepare authorized contest operations|High|SSG-G18|REQ-ONLINE-001 REQ-ONLINE-003 REQ-ONLINE-004 REQ-PRODUCT-003|Codex-executable|
|SSG-91 (projected)|SSG-E12|SSG-E12|P4 cross-platform release readiness|—|—|REQ-COMM-001 REQ-DESIGN-006 REQ-ONLINE-001 REQ-PRODUCT-002 REQ-PRODUCT-003 REQ-RELEASE-001|Epic|
|SSG-92 (projected)|SSG-G14|SSG-E12|[HUMAN ONLY] Approve offline release scope and accounts|Highest|SSG-G06|REQ-PRODUCT-002 REQ-RELEASE-001|Human-only|
|SSG-93 (projected)|SSG-R41|SSG-E12|Prepare reproducible signed release candidates and store handoff|High|SSG-G14, SSG-R08|REQ-PRODUCT-002 REQ-RELEASE-001|Codex-executable|
|SSG-94 (projected)|SSG-G15|SSG-E12|[HUMAN ONLY] Accept offline candidate and record any submission decision|Highest|SSG-R41|REQ-RELEASE-001|Human-only|
|SSG-95 (projected)|SSG-R48|SSG-E12|Rehearse the comprehensive release candidate|High|SSG-R41, SSG-R45, SSG-R46, SSG-R47|REQ-COMM-001 REQ-DESIGN-006 REQ-ONLINE-001 REQ-PRODUCT-002 REQ-PRODUCT-003 REQ-RELEASE-001|Codex-executable|
|SSG-96 (projected)|SSG-G19|SSG-E12|[HUMAN ONLY] Accept comprehensive candidate and record any submission decision|Highest|SSG-R48|REQ-COMM-001 REQ-DESIGN-006 REQ-ONLINE-001 REQ-RELEASE-001|Human-only|
