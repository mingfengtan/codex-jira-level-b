# Dependencies

Arrows run from prerequisite to dependent. The graph shows every new prerequisite edge in the extended plan. Original mapped prerequisites appear where a new item depends on them. Jira creation follows plan order and execution follows the links.

```mermaid
graph TD
  SSG_016 --> SSG_R01
  SSG_R01 --> SSG_G01
  SSG_R01 --> SSG_R02
  SSG_008 --> SSG_R02
  SSG_R01 --> SSG_R03
  SSG_G01 --> SSG_R03
  SSG_011 --> SSG_R03
  SSG_R01 --> SSG_R04
  SSG_015 --> SSG_R04
  SSG_R02 --> SSG_R05
  SSG_G01 --> SSG_R05
  SSG_015 --> SSG_R05
  SSG_R02 --> SSG_R06
  SSG_G01 --> SSG_R06
  SSG_R02 --> SSG_R07
  SSG_R03 --> SSG_R07
  SSG_R04 --> SSG_R07
  SSG_R06 --> SSG_R07
  SSG_013 --> SSG_R07
  SSG_R03 --> SSG_R08
  SSG_R04 --> SSG_R08
  SSG_R05 --> SSG_R08
  SSG_R07 --> SSG_R08
  SSG_R08 --> SSG_G02
  SSG_G02 --> SSG_G03
  SSG_G03 --> SSG_R09
  SSG_R42 --> SSG_R09
  SSG_007 --> SSG_R09
  SSG_R44 --> SSG_R10
  SSG_005 --> SSG_R10
  SSG_R10 --> SSG_R11
  SSG_R09 --> SSG_R12
  SSG_R44 --> SSG_R12
  SSG_R02 --> SSG_R12
  SSG_R10 --> SSG_R13
  SSG_R13 --> SSG_R14
  SSG_R14 --> SSG_R15
  SSG_R11 --> SSG_R16
  SSG_R12 --> SSG_R16
  SSG_R15 --> SSG_R16
  SSG_R07 --> SSG_R16
  SSG_R42 --> SSG_R16
  SSG_R16 --> SSG_G04
  SSG_G02 --> SSG_R42
  SSG_007 --> SSG_R42
  SSG_R09 --> SSG_R44
  SSG_006 --> SSG_R44
  SSG_R05 --> SSG_R44
  SSG_G02 --> SSG_G05
  SSG_G05 --> SSG_R17
  SSG_014 --> SSG_R17
  SSG_R17 --> SSG_R18
  SSG_R17 --> SSG_R19
  SSG_R18 --> SSG_R19
  SSG_R43 --> SSG_R19
  SSG_R19 --> SSG_R20
  SSG_G04 --> SSG_R20
  SSG_R43 --> SSG_R20
  SSG_R20 --> SSG_R21
  SSG_R18 --> SSG_R21
  SSG_R21 --> SSG_R22
  SSG_R24 --> SSG_R22
  SSG_R19 --> SSG_R23
  SSG_G05 --> SSG_R23
  SSG_R17 --> SSG_R24
  SSG_G05 --> SSG_R24
  SSG_R18 --> SSG_R25
  SSG_R20 --> SSG_R25
  SSG_R21 --> SSG_R25
  SSG_R22 --> SSG_R25
  SSG_R23 --> SSG_R25
  SSG_R24 --> SSG_R25
  SSG_R25 --> SSG_G06
  SSG_G05 --> SSG_R43
  SSG_R09 --> SSG_R43
  SSG_R42 --> SSG_R26
  SSG_R09 --> SSG_R26
  SSG_R43 --> SSG_R26
  SSG_R26 --> SSG_R27
  SSG_R15 --> SSG_R27
  SSG_R21 --> SSG_R27
  SSG_G04 --> SSG_R27
  SSG_R27 --> SSG_R28
  SSG_R28 --> SSG_R29
  SSG_R29 --> SSG_R30
  SSG_R42 --> SSG_R30
  SSG_R30 --> SSG_G07
  SSG_G06 --> SSG_G08
  SSG_G08 --> SSG_R31
  SSG_R17 --> SSG_R31
  SSG_R31 --> SSG_R32
  SSG_R24 --> SSG_R32
  SSG_R31 --> SSG_R33
  SSG_R24 --> SSG_R33
  SSG_R31 --> SSG_R34
  SSG_R05 --> SSG_R34
  SSG_G08 --> SSG_R35
  SSG_R17 --> SSG_R35
  SSG_R32 --> SSG_G09
  SSG_R33 --> SSG_G09
  SSG_R34 --> SSG_G09
  SSG_R35 --> SSG_G09
  SSG_G09 --> SSG_G16
  SSG_G16 --> SSG_R45
  SSG_G07 --> SSG_G10
  SSG_R33 --> SSG_G10
  SSG_G10 --> SSG_R36
  SSG_R30 --> SSG_R36
  SSG_R33 --> SSG_R36
  SSG_R36 --> SSG_G11
  SSG_G11 --> SSG_G17
  SSG_G17 --> SSG_R46
  SSG_G06 --> SSG_G12
  SSG_G12 --> SSG_R37
  SSG_R09 --> SSG_R37
  SSG_R15 --> SSG_R37
  SSG_R37 --> SSG_R38
  SSG_R21 --> SSG_R38
  SSG_R38 --> SSG_R39
  SSG_G12 --> SSG_R39
  SSG_R39 --> SSG_R40
  SSG_R40 --> SSG_G13
  SSG_G13 --> SSG_G18
  SSG_G18 --> SSG_R47
  SSG_G06 --> SSG_G14
  SSG_G14 --> SSG_R41
  SSG_R08 --> SSG_R41
  SSG_R41 --> SSG_G15
  SSG_R41 --> SSG_R48
  SSG_R45 --> SSG_R48
  SSG_R46 --> SSG_R48
  SSG_R47 --> SSG_R48
  SSG_R48 --> SSG_G19
  SSG_G05 --> SSG_R49
  SSG_R17 --> SSG_R49
  SSG_R09 --> SSG_R49
  SSG_R03 --> SSG_R49
  SSG_R07 --> SSG_R49
  SSG_R44 --> SSG_R49
  SSG_R18 --> SSG_R49
  SSG_R49 --> SSG_R19
  SSG_R49 --> SSG_R25
```

G02 accepts recovered core play. R42 adds the bundled content seam, while G03 and R09 define advanced physics and replay inputs. R44 proves advanced contact behavior, and G04 accepts playable advanced lessons. In parallel, G05 defines the economic rules, R17 supplies transactions and R43 supplies a shared loadout evaluator. They converge at G06 through the shop, equipment, progression and reward flows.

G07 accepts manual authoring, legal witnesses, generated levels and local pack installation. The commercial, pack and competition branches retain their sandbox/pilot acceptance and separate production authorization. G14 → R41 → G15 is the offline-only candidate path. R45, R46 and R47 join R41 at R48 for comprehensive candidate review in G19.

R49 implements the SSG-23 coin amendment after G05, R17, R09, R03, R07, R44 and R18. It directly blocks R19 and R25. R21 inherits it through R19 → R20 → R21, covering earned-coin slot acquisition without a redundant direct edge.

## Coin acquisition and acceptance flow

The R49 links were added with the coin-plan extension. The current staged mapping identifies R49 as **SSG-65**. Its seven prerequisites remain G05, R17, R09, R03, R07, R44 and R18. G05 is the owner decision gate for unresolved retry indexing, settlement, claims, spawn persistence and migration rules.

This focused view highlights the direct coin dependencies and the existing shop/card and integration/acceptance chains. The complete graph above retains the other prerequisites of each issue.

```mermaid
graph LR
  SSG_G05["G05 · SSG-46<br/>Owner economy approval"] --> SSG_R49["R49 · SSG-65<br/>Physical coin acquisition"]
  SSG_R17["R17 · SSG-47<br/>Durable attempt transactions"] --> SSG_R49
  SSG_R09["R09 · SSG-34<br/>Content and replay definitions"] --> SSG_R49
  SSG_R03["R03 · SSG-25<br/>Scoring compatibility"] --> SSG_R49
  SSG_R07["R07 · SSG-29<br/>Optional collection routes"] --> SSG_R49
  SSG_R44["R44 · SSG-44<br/>Contact compatibility"] --> SSG_R49
  SSG_R18["R18 · SSG-48<br/>Player XP integration"] --> SSG_R49
  SSG_R49 --> SSG_R19["R19 · SSG-49<br/>Earned-coin shop"]
  SSG_R19 --> SSG_R20["R20 · SSG-50<br/>Equipment placement"]
  SSG_R20 --> SSG_R21["R21 · SSG-51<br/>Counter cards and permanent slots"]
  SSG_R49 --> SSG_R25["R25 · SSG-55<br/>Integrated economy verification"]
  SSG_R21 --> SSG_R25
  SSG_R25 --> SSG_G06["G06 · SSG-56<br/>Owner offline acceptance"]
```

R49 directly blocks the shop and integrated verification. Card-slot work inherits R49 through the shop and equipment tasks. G06 stays blocked by R25. The 2026-12-03 Jira criteria updates required no link changes because these links were already present. The live audit at that time reported all 126 staged dependencies OK.

The diagram was checked against all three current YAML plans and the staged mapping. The complete graph contains all 142 Cycle 2 prerequisite edges from the extended plan. The staged offline plan contains 126 total dependencies, including the 30 original edges retained in YAML. The human gates require affirmative owner acceptance before downstream authorization.
