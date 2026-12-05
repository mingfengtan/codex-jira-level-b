# Critical plan review

> Historical record of the previous workflow. Current execution follows the [engineering policy](../../ENGINEERING-POLICY.md) and Cycle 2 plans.

This report records the original proposal at review time. The acceptance criteria, dependencies and forecasts were revised afterward. [Current findings and dispositions](cycle-adoption.md)

The requirement catalog and code findings were established before comparing with planning/chatgpt-proposal. A second pass challenged the plan against owner, architecture, game design, QA, maintenance and scheduler concerns. Findings below describe the revised delivered plans.

|Perspective|Challenge|Revision or outcome|
|---|---|---|
|Owner|All Done tickets still omitted original game scope|72 requirement rows map the original source through implemented behavior and remaining work. Player XP, lives, sound/haptics and optional 3D receive explicit treatment.|
|Game design|Ten precise replays can hide frustrating controls|Explicit placement/aim/Launch recovery, tutorial, launch tolerance samples and human attempts/time evidence precede core acceptance.|
|QA|Tests encode the wrong score and gesture behavior|Dedicated +10 repair and input regression criteria assert original observable behavior. Native evidence distinguishes build, automated execution and human playtesting.|
|Architecture|Advanced jets/fields can tunnel through discrete contacts|Shared schema/replay upgrade and bounded fields/swept contacts precede advanced content and editor parity. Numerical rules are a blocking owner decision.|
|Maintenance|Adding economy overwrites older save concepts|R17 introduces compatible transactional state and operation IDs with v1-v3 fixtures before XP/shop/cards. Existing historical bests require explicit scoring-version treatment.|
|Scope|One giant advanced ball issue mixes four controls|Continuous jets and stoppable variants are separate PRs. Physics, economy and editor receive distinct human acceptance gates.|
|Scheduler|A new Epic could consume projected SSG-21|R01 is appended to mapped E04. The real apply traversal was simulated with original mapping.|
|Authorization|Human gate is just a Task under the schema|Every gate says Human-only, excludes codex-ready eligibility and requires explicit owner evidence. README documents the manual enforcement limitation.|
|Execution|Approved rules are outside the coding worktree|Every executable description requires approved values/fixtures copied into Jira or versioned SSG docs before Ready.|
|Services|Backend-free original scope conflicts with online services|Commerce, downloads and m-v-n have separate authorization gates requiring explicit service and cost decisions.|
|Release|A candidate could pass before optional branches are accepted|Comprehensive release G14 joins monetization, downloadable content and multiplayer gates. Earlier offline release needs an explicit scope/dependency amendment.|
|Coverage|Unspecified life, other items and incomplete card sentence tempt invented rules|PD09/PD11/PD14 and owner gates preserve unresolved requirements without invented semantics.|

## Comparison with the previous ChatGPT proposal

The earlier proposal correctly identified scope compression into P0/P1, explicit-launch drift, audio toggles, XP/economy omissions, bounded search witnesses, cumulative mapping and first executable issue placement. Its explicit statement that application source/runtime/Jira were unavailable was appropriate for its inputs. This audit adds verified source paths, current tests, remote-main equality and read-only Jira evidence.

The earlier full plan contains 7 new Epics, 40 executable items and 8 gates. This plan contains 8 new Epics, 41 executable items and 15 gates. Extra gates cover early presentation/scoring, physics design and acceptance, independent economy/offline acceptance, GUI acceptance, downloadable content acceptance, multiplayer acceptance and release scope. The exact breakdown differs because staging and release branches are separated.

Important changes include the confirmed 25-point asset defect, production linear campaign, absent audio/haptics consumers and recoverable native integration setup failure followed by a passing unchanged native rerun. The previous plan broadly proposed flight polish. The revised plan directs high-speed contact work before advanced forces and preserves existing production sessions. Four jets become continuous and stoppable PRs with replay timing. Purchase settlement, interrupted inventory reservation, subscription periods, refund/restore, download rollback and match ledgers receive concrete criteria.

The earlier README overwrites root plan.yaml when importing extensions. This README uses a durable separate staging pair seeded once from the original mapping and reused on offline→extended upgrades. It explains the remote-create/local-persist crash window. The original plan and ledger are preserved. Earlier release acceptance depended only on release preparation and could finish before downloads or commercial acceptance. This full-roadmap release explicitly joins all included branches.

## Residual risks and ticket sizing

R10 field/contact work and R17 migration/transaction work are the broadest prerequisite PRs. Their scope is cohesive, but the owner should size them after approving numeric rules. Split only by preserving the stable parent scope and introducing explicit child prerequisites through a reviewed plan revision. R41 prepares a submission packet and candidate, with upload authorization left to the owner gate and a later authorized execution task. No production upload is implied by roadmap creation.

Coverage review found no silently dropped original requirements. Conditional Bazel use and unspecified other items remain documented decisions/deferrals. Accessibility and deterministic physics are refined-brief elaborations. Automated validation establishes schema/graph/preservation properties. Human checks remain necessary for fun, visual quality, input comfort, content difficulty and policy/service authorization.
