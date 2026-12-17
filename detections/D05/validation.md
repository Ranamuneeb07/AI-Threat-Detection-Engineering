# D05 · Validation

F must reject ambiguous roots. H keeps the earliest contact for the same destination. The variant puts the connection before child creation.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 3 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D05. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | A direct child connects at minute 8. | 1 | child-A 11:28 601 Child |
| B | The root connects at exactly minute 15. | 1 | root-B 11:35 602 Root |
| C | The root connects at minute 16. | 0 | NONE |
| D | The same destination was seen exactly 14 days before the start. | 0 | NONE |
| E | The connection comes from an unrelated process key. | 0 | NONE |
| F | Two roots match the evidence command and hash. | 0 | NONE |
| G | Evidence hash differs from the process hash. | 0 | NONE |
| H | Two valid contacts at minutes 8 and 9 share one destination. | 1 | root-H 11:28 608 Root |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | A recorded network event precedes child creation | NONE |

## Native evidence

Run the [source check](preflight.kql) in Defender XDR Advanced Hunting and confirm [field coverage](README.md). Use an approved normal example. Inspect RootKey, NetKey, ChildTime, network ReportId and proxy logs. Validate security tooling and rotating endpoints. Use transfer records and incident context before assessing disclosure.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
