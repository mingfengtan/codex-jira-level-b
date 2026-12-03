# Proposed Jira issue order and dependency index

Forecast only: assumes all 20 original issues are mapped, SSG-20 is the last allocated issue, and no concurrent issue creation. Jira assigns actual keys; `plan.applied.json` is authoritative. Old task IDs below are plan IDs, not Jira keys. New first issue is an executable audit under existing E04; new epics also consume Jira numbers.

| Expected Jira key | Stable plan ID | Phase | Type | Summary | Direct prerequisite plan IDs |
|---|---|---|---|---|---|
| SSG-21 | SSG-017 | P1 | Task | Audit shipped MVP against original requirements on a running app | SSG-016 |
| SSG-22 | SSG-E05 | P1 | Epic | P1.1 Recover product fidelity and playable MVP | — |
| SSG-23 | SSG-018 | P1 | Story | Restore explicit launch and reliable touch/mouse aiming | SSG-017, SSG-008, SSG-012 |
| SSG-24 | SSG-019 | P1 | Story | Make the level graph and navigation match the product vision | SSG-017, SSG-015 |
| SSG-25 | SSG-020 | P1 | Story | Polish flight, collision and outcome feedback | SSG-018, SSG-010, SSG-012 |
| SSG-26 | SSG-021 | P1 | Story | Deliver functional music, effects and basic themes | SSG-019, SSG-020 |
| SSG-27 | SSG-022 | P1 | Story | Rebalance and playtest the ten existing levels | SSG-020, SSG-013 |
| SSG-28 | SSG-023 | P1 | Task | Add independent end-to-end and measured platform acceptance coverage | SSG-018, SSG-019, SSG-020, SSG-021, SSG-022, SSG-016 |
| SSG-29 | SSG-024 | P1 | Human gate | [OWNER GATE] Accept repaired offline MVP before advanced gameplay | SSG-023 |
| SSG-30 | SSG-E06 | P2 | Epic | P2 Advanced deterministic physics and ball mechanics | — |
| SSG-31 | SSG-025 | P2 | Task | Extend level schema for advanced entities and restrictions | SSG-024, SSG-007, SSG-009 |
| SSG-32 | SSG-026 | P2 | Story | Implement adjustable-angle reflectors | SSG-025, SSG-010 |
| SSG-33 | SSG-027 | P2 | Story | Implement gravity and anti-gravity sources | SSG-025, SSG-005 |
| SSG-34 | SSG-028 | P2 | Story | Implement black-hole attraction and destruction | SSG-027, SSG-006 |
| SSG-35 | SSG-029 | P2 | Story | Implement normal, light and heavy ball profiles | SSG-025, SSG-027 |
| SSG-36 | SSG-030 | P2 | Story | Implement four fuel-limited jet ball variants | SSG-029, SSG-018 |
| SSG-37 | SSG-031 | P2 | Story | Author advanced mechanic tutorial levels and replay evidence | SSG-026, SSG-027, SSG-028, SSG-029, SSG-030, SSG-022 |
| SSG-38 | SSG-E07 | P2 | Epic | P2 Offline player progression, equipment, cards and economy | — |
| SSG-39 | SSG-032 | P2 | Human gate | [OWNER GATE] Approve economy, player leveling and equipment/card rules | SSG-024 |
| SSG-40 | SSG-033 | P2 | Story | Implement persistent player XP, leveling and failure penalties | SSG-032, SSG-011, SSG-014 |
| SSG-41 | SSG-034 | P2 | Task | Implement atomic inventory, item catalog and economy ledger | SSG-032, SSG-014, SSG-025 |
| SSG-42 | SSG-035 | P2 | Story | Build earned-coin pre-level shop and inventory UI | SSG-034, SSG-033, SSG-031, SSG-019 |
| SSG-43 | SSG-036 | P2 | Story | Enable pre-launch equipment selection and obstacle placement | SSG-035, SSG-026, SSG-028, SSG-030 |
| SSG-44 | SSG-037 | P2 | Story | Implement level prohibitions and counter-card overrides | SSG-036, SSG-032 |
| SSG-45 | SSG-038 | P2 | Story | Implement sequential permanent card-slot unlocking | SSG-037, SSG-033, SSG-034 |
| SSG-46 | SSG-039 | P2 | Story | Implement rare time-limited card-slot effects | SSG-038, SSG-032 |
| SSG-47 | SSG-040 | P2 | Story | Implement approved life item and retry behavior | SSG-034, SSG-035, SSG-032 |
| SSG-48 | SSG-041 | P2 | Story | Implement offline seasonal mystery boxes and free rewards | SSG-034, SSG-032, SSG-039, SSG-040 |
| SSG-49 | SSG-042 | P2 | Task | Verify integrated offline economy and equipment progression | SSG-041, SSG-040, SSG-038, SSG-039, SSG-031 |
| SSG-50 | SSG-E08 | P2 | Epic | P2 Desktop level designer and offline content pipeline | — |
| SSG-51 | SSG-043 | P2 | Story | Build desktop GUI level editor with validated export | SSG-025, SSG-031 |
| SSG-52 | SSG-044 | P2 | Story | Add interactive editor playtest and deterministic replay | SSG-043, SSG-030, SSG-037 |
| SSG-53 | SSG-045 | P2 | Task | Implement bounded solution search with replay witnesses | SSG-044 |
| SSG-54 | SSG-046 | P2 | Story | Add option-driven level generation and difficulty categories | SSG-045 |
| SSG-55 | SSG-047 | P2 | Task | Export validated local level packs and release handoff | SSG-046, SSG-042 |
| SSG-56 | SSG-048 | P2 | Human gate | [OWNER GATE] Accept complete offline gameplay and designer milestone | SSG-047, SSG-042 |
| SSG-57 | SSG-E09 | P3 | Epic | P3 Monetization and premium entitlements (approval-gated) | — |
| SSG-58 | SSG-049 | P3 | Human gate | [OWNER GATE] Approve monetization economics, platform policy and service boundaries | SSG-048 |
| SSG-59 | SSG-050 | P3 | Task | Implement sandbox purchase and entitlement foundation | SSG-049, SSG-034 |
| SSG-60 | SSG-051 | P3 | Story | Implement sandbox coin packs and approved bonus gift tiers | SSG-050, SSG-041 |
| SSG-61 | SSG-052 | P3 | Story | Implement sandbox subscriptions and monthly rewards | SSG-050, SSG-041 |
| SSG-62 | SSG-053 | P3 | Story | Implement free and premium theme entitlement UI | SSG-052, SSG-021 |
| SSG-63 | SSG-054 | P3 | Story | Implement approved test-mode advertising and consent flow | SSG-049, SSG-050 |
| SSG-64 | SSG-055 | P3 | Human gate | [OWNER GATE] Verify and accept sandbox monetization | SSG-051, SSG-052, SSG-053, SSG-054 |
| SSG-65 | SSG-E10 | P4 | Epic | P4 Downloadable content and cross-platform release readiness (approval-gated) | — |
| SSG-66 | SSG-056 | P4 | Human gate | [OWNER GATE] Approve downloadable content architecture and release boundaries | SSG-048 |
| SSG-67 | SSG-057 | P4 | Story | Implement authorized versioned level-pack download and offline cache | SSG-056, SSG-047, SSG-052 |
| SSG-68 | SSG-058 | P4 | Task | Prepare platform build, signing and release handoff | SSG-056, SSG-047, SSG-023 |
| SSG-69 | SSG-059 | P4 | Human gate | [OWNER GATE] Accept release candidate and authorize any store submission separately | SSG-058 |
| SSG-70 | SSG-E11 | P4 | Epic | P4 Online contests and m-v-n multiplayer (future approval-gated) | — |
| SSG-71 | SSG-060 | P4 | Human gate | [OWNER GATE] Approve multiplayer game rules and online architecture | SSG-048 |
| SSG-72 | SSG-061 | P4 | Task | Implement deterministic local contest and team rules prototype | SSG-060, SSG-030, SSG-038 |
| SSG-73 | SSG-062 | P4 | Story | Implement symmetric forbid cards and cross-player trajectory tools | SSG-061, SSG-037 |
| SSG-74 | SSG-063 | P4 | Story | Implement approved multiplayer transport and lobby prototype | SSG-062, SSG-060 |
| SSG-75 | SSG-064 | P4 | Task | Verify multiplayer contest pilot and owner acceptance | SSG-063, SSG-062 |
