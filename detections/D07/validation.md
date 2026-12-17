# D07 · Validation

G requires a recorded wrapper. H contains four categories. The variants remove the wrapper and replace one network query with a configuration change.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 4 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D07. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Three categories over four minutes with no history. | 1 | 11:04 3 3 |
| B | Third category appears at exactly five minutes. | 1 | 11:05 3 3 |
| C | Third category appears at six minutes. | 0 | NONE |
| D | Third category belongs to another parent process. | 0 | NONE |
| E | Three events cover only two categories. | 0 | NONE |
| F | Each category appears on three earlier days. | 0 | NONE |
| G | One rare network category arrives through a verified cmd.exe child. | 1 | 11:04 3 1 |
| H | A fourth category appears at minute five. | 1 | 11:05 4 4 |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | Configuration change is not a network discovery query | NONE |
| G | Missing shell creation removes the indirect link | NONE |

## Native evidence

Run the [source check](preflight.kql) in Defender XDR Advanced Hunting and confirm [field coverage](README.md). Use an approved normal example. Inspect Parent, Tree, Anchor, Kinds and Rare against support schedules. Check D08 for subsequent remote activity. Compare direct and wrapper paths before merging cases.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
