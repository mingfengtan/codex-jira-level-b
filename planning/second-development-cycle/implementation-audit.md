# Implementation audit

> Historical record of the previous workflow. Current execution follows the [engineering policy](../../ENGINEERING-POLICY.md) and Cycle 2 plans.

Audit performed 2026-12-02 America/Los_Angeles against SSG main `090fc492bd09d442e3f872f8b533046a28b4146f`. A read-only `git ls-remote origin refs/heads/main` returned the same hash. This audit examined original/refined briefs, original plan/schema/mapping, domain/data/game/UI source, all bundled content, test and integration entry points, tool scripts, documentation, platform configuration, CI and merged history. Earlier proposal material was consulted after independent findings.

## Baseline and current evidence

Read-only Jira search using the scheduler-configured SSG site returned exactly SSG-1…SSG-20, last page true. The four Epics remain To Do and all 16 executable leaves are Done. Their inward blockers agree with the original mapping's 30 edges. Git history contains merged task PRs through SSG-20 and an intermediate refactor `7c10831`. Current source status was inspected. Original plan, mapping, application source, checkpoints and Jira were left intact by this planning work.

Commands ran in `/private/tmp/ssg-cycle-audit.08j5m4/ssg` with isolated SDK/pub/config caches. The copied SDK reports Dart 3.14.0 on macos_arm64 and Flutter 3.50.1 per the existing toolchain. Set `PUB_CACHE=/private/tmp/ssg-cycle-audit.08j5m4/pub` and `XDG_CONFIG_HOME=/private/tmp/ssg-cycle-audit.08j5m4/xdg`, using SDK binaries under `/private/tmp/ssg-cycle-audit.08j5m4/sdk/bin`. No dependency upgrades or feature changes were made. Native build outputs are disposable audit artifacts outside the repositories.

|Evidence|Command|Current observed result|
|---|---|---|
|E1|`flutter test --no-pub --reporter expanded`|207 tests passed, exit 0. Initial restricted execution failed because localhost runner sockets were denied. The rerun with approved tool access passed.|
|E2|`dart run tool/validate_levels.dart`|10 levels validated, exit 0.|
|E4|`flutter analyze --no-pub`|No issues, exit 0.|
|E5|`dart format --output=none --set-exit-if-changed lib test integration_test tool`|67 files checked, zero changed, exit 0.|
|E6|`flutter build macos --debug --no-pub`|Built Debug/ssg.app, exit 0. Xcode reports an always-run script-phase warning.|
|E7|`flutter build ios --simulator --debug --no-codesign --no-pub`|Built iphonesimulator/Runner.app, exit 0. This is build evidence.|
|E8|`flutter test integration_test/offline_mvp_test.dart -d macos --no-pub`|Final rerun passed 2 native integration scenarios, exit 0, after creating the missing empty sandbox cache directory. Initial setup failures are described below.|
|E9|`dart run tool/measure_simulation.dart`|228200 steps over 200 measured iterations after 20 warmups. 169429 microseconds of simulation advances, approximately 1346877 steps/second, discarded simulation time 0. CPU JIT measurement on macos_arm64.|
|E10|`flutter build apk --debug --no-pub` with isolated GRADLE_USER_HOME|Debug APK built successfully, exit 0, in 112.4 seconds. No emulator or device gameplay was run.|
|E11|Native UI inspection using computer-use app binding|Unavailable because Computer Use permissions are not granted. No screenshot or manual native playthrough was obtained.|

The two native integration attempts initially failed during fixture setup. Default `getTemporaryDirectory()` returned a missing sandbox cache path, causing PathNotFoundException. The supported `SSG_TEST_SAVE_ROOT` override pointing to the audit temp tree received PathAccessException from the application sandbox. Both then emitted a teardown LateInitializationError because the directory variable had not initialized. The latter is a test robustness defect, distinct from gameplay correctness. A subsequent recovery created only the missing empty app cache directory through approved access and reran the unchanged tests. Final results are recorded below.

E1 includes real production ShotSession replay of all ten levels, widget rendering/input, scoring, persistence/migrations, corruption handling and offline scenarios. `test/support/offline_mvp_scenarios.dart:81` explicitly disposes and reloads a widget tree from disk. OS process kill/relaunch, human learning, audio perception, actual assistive-technology traversal and mobile device performance need separate verification. E9 measures CPU simulation throughput and supplies no rendered FPS result. Android/iOS physical input and iOS device profile builds were not exercised. CI history was not retrieved or triggered.

## Confirmed discrepancies

|Finding|Concrete evidence|User impact and remediation|
|---|---|---|
|Ten-point rule violated|All ten `assets/levels/*.yaml` set `scoring.coinPoints: 25`, e.g. 05-coins.yaml:37. `lib/domain/level/shot_session.dart:51` forwards it and `scoring_rules.dart:99` multiplies it.|Two coins yield 50 coin-score points. R03 restores +10, retunes prospective thresholds and preserves old records explicitly.|
|Gesture release starts flight|`lib/game/launch_input.dart:58` launches if aiming. `ssg_game_view.dart:153` wires pan end. `test/widget_test.dart:437` explicitly tests release-to-launch.|A player cannot reliably adjust aim and then choose Launch. R02 restores independent positioning, aiming and explicit Launch.|
|Music/effects preferences lack output|`lib/ui/settings_screen.dart` persists toggles; `GameSettings` calls them stored preferences. No audio assets/backend/event consumer appears in source or pubspec dependencies.|On/off settings cannot demonstrate playback. R05 adds licensed music/effects/haptics and independent controls.|
|Production map has no branch|`assets/campaign.yaml` and all nextLevelIds form one chain. `level_graph_layout.dart` and synthetic branch tests support layout.|Code capability supplies no branching campaign experience. R04 authors and tests actual branch content.|
|Green/score presentation weakened|`lib/ui/level_map.dart:165` uses theme tertiaryContainer for completed nodes. Node shows stars and state, with no best score.|Completed states may use other colors and omit score context. R04 requires green across themes and score display.|
|Player progression conflated with campaign state|`progression_state.dart` stores wallet, level bests and unlocked keys. `SaveCodec` format 3 stores preferences and that progression.|Player XP, player level, consumed thresholds and independent achievements are absent. R17/R18 provide distinct state.|
|Full equipment economy absent|No shop, item catalog, owned placement, cards, slots, lives or seasonal rewards appear in app entry paths.|R17–R25 cover remaining offline economy after decisions.|
|Advanced simulation remains unused scaffolding|`level_simulation.dart` creates zero-force production simulation; fixed-step force hooks exist. Schema rejects P2 entities.|Mass fields alone supply no selectable balls or fields. R09–R16 connect advanced rules to production.|
|GUI/generation absent|`tool/validate_levels.dart` and replay fixtures are present. No GUI authoring, generator or bounded search exists.|R26–R30 build shared production content workflow.|
|Commercial/online scope deferred|No IAP/subscription/ad/remote pack/contest adapters or service definitions.|R31–R41 retain scope behind explicit authorization gates.|

## Tests that pass while product requirements fail

`test/domain/level_result_test.dart` verifies configurable arithmetic and `test/fixtures/campaign_replays.yaml` records the current 25-point outcomes. `test/support/offline_mvp_scenarios.dart:133` expects score 156 after collecting two coins. These protect current data instead of independently enforcing original +10. `test/widget_test.dart:437` protects gesture launching. Settings persistence tests assert booleans and widget state without observable sound/haptic output. Synthetic graph layout coverage does not require a branch in the shipped campaign. Exact successful replays prove a trajectory exists, while the production levels progressively shrink target radius to six and narrow launch windows. No measured human discoverability evidence establishes that these levels are enjoyable.

The existing suite still has substantial value. Architecture boundaries, bounded fixed stepping, grazing/corner collision cases, every production replay, best-score retention, once-only first-win awards, versioned save migration and simulated failed writes are reusable regression foundations. R01/R08 add explicit requirement-level and native evidence without discarding them.

## Architecture assessment

The present domain/data/game/UI split supports incremental extension. `ShotSession` already owns authoritative attempt state and invokes the shared fixed-step core. Flame adapts update/render, and Flutter owns navigation. Pure Dart storage and domain interfaces are sensible extension boundaries. A rewrite is unnecessary.

Advanced forces require a validated entity/profile representation and one authoritative simulation factory. Editor preview/search must call that same factory and rule evaluator. Jet toggles, placement and card activation become versioned timed input events so search witnesses remain replayable. The current `_observeStep` checks circle overlap at the final sampled position and the surface resolver resolves discrete overlaps. New speeds/forces need continuous/swept collision coverage and explicit ordering to avoid tunneling and inconsistent simultaneous capture/target outcomes. This is a forward compatibility risk based on static inspection, with no claim of an observed shipped-level tunneling failure.

The current save codec migrates older versions and rejects corrupt/future data. `LocalSaveStorage` serializes updates within an instance. `FileSaveBackend` documents one writer and writes/flushed staging content before rename. Multiple processes or storage instances sharing a path lack a global transaction guarantee. New ledger/reservation/reward state should remain under one ownership boundary and use operation IDs for idempotent retries. Save version additions need fixtures for actual v1/v2/v3 data, zero-coin first wins and migrated full wallets. Imported packs need stable graph IDs so existing progress stays attached.

`SsgApp` coordinates loading, settings, queued results and disk failure recovery. Adding catalog, XP and remote entitlements directly into that widget would increase coupling. Extend domain transactions and expose explicit view models/controllers only where a concrete feature needs them. Keep collision geometry independent from presentation style and optional 3D assets. Remote entitlement checks belong at a replaceable boundary so offline campaign startup avoids network dependence.

CI `flutter_quality.yml` runs format/analyze/tests and Android debug/profile builds on Ubuntu for PRs. Apple builds and native macOS integration run only on workflow_dispatch. A merged PR therefore does not establish Apple build/runtime success. Future acceptance evidence must record runner/device and actual result. Platform IDs are still com.example.ssg placeholders. Store credentials, signing ownership, age/privacy declarations and release operations require their separate gates.

## Root causes

The refined brief explicitly constrained automatic generation to P0/P1 and 12–20 tasks. The orchestrator prompt repeats that boundary. The complete owner vision became roadmap prose without executable dependency gates. Task descriptions then weakened specific behavior into configurable or persisted abstractions. The coding worker receives Jira descriptions and acceptance criteria, so omitted product requirements had no independent enforcement. Test fixtures repeated generated choices, and product-owner acceptance lacked blocking milestone issues. SSG-20 correctly documented blocked native work, but Jira Done did not retain that product acceptance distinction.

The new plans restore the full requirement inventory, independent behavior criteria, staged owner decisions, production-engine evidence and human acceptance. Proposed defaults remain in product-decisions.md until approved. Native inspection limitations and service/policy decisions remain open evidence work.

## Final native recovery result

The unchanged macOS integration command passed both tests after the missing `~/Library/Containers/com.example.ssg/Data/Library/Caches/com.example.ssg` directory was created with approved access. That empty cache-directory creation was the only audit setup outside the isolated temporary tree. Temporary save fixtures are removed by the existing test teardown. Both win→disk→widget reload/unlock and failure→retry→win→repeat reward scenarios passed. Flutter still reported `Failed to foreground app; open returned 1`, so the result establishes native automated execution while foreground interaction remains unobserved. The supported save-root override was not needed on the successful run. R01 includes robust fixture initialization and explicit failure reporting.

Current smoke builds passed for Android debug, macOS debug and unsigned iOS simulator debug. Profile native builds, physical Android/iOS integration, human playtesting and rendered-frame profile baselines were not performed. E9 is the only new performance measurement.
