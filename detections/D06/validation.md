# D06 · Validation

B exercises a quoted CLI path and scoped package. F suppresses one pinned pair. Its variant adds a second tool and must return unresolved.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 4 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D06. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Direct child at +5 min. Its write follows one minute later. | 1 | 11:25 11:26 pt-tool@2.0.0 |
| B | One shell. Child at +10 min and write ten minutes after the child. | 1 | 11:30 11:40 @scope/pt-tool@2.0.0 |
| C | Child arrives 11 minutes after the parent. | 0 | NONE |
| D | Nested install lacks a global flag. | 0 | NONE |
| E | Child points to an unrelated parent. | 0 | NONE |
| F | Exact approved root and tool version pair. | 0 | NONE |
| G | Global child with no manifest write. | 1 | 11:25 - pt-tool@2.0.0 |
| H | The manifest write is 11 minutes after the child. | 1 | 11:25 - pt-tool@2.0.0 |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| B | Intermediate process starts after its child | NONE |
| F | A second package cannot borrow an approved pair | 11:25 11:26 unresolved |

## Native evidence

Run the [source check](preflight.kql) in Defender XDR Advanced Hunting and confirm [field coverage](README.md). Use an approved normal example. Compare root, bridge, child and registry release records with the authorized job. Build image provisioning and lifecycle hooks can be legitimate.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
