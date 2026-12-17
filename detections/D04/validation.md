# D04 · Validation

A is a file argument. B is only a path argument. E is an unresolved shortcut. The altered filename in the variant must leave a write without a process link.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 6 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D04. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Process five minutes after a matching logon. | 1 | File argument 11:30 401 |
| B | Process exactly ten minutes later. Two prior devices. | 1 | Path argument 11:35 402 |
| C | Process eleven minutes after logon. | 1 | Write only - 403 |
| D | Process has logon ID 89. The logon has LogonId 88. | 1 | Write only - 404 |
| E | Recent .lnk write without a verified target. | 1 | Resolve shortcut - 405 |
| F | Process creation exactly 24 hours after the previous day’s write. | 1 | File argument 11:30 406 |
| G | Three earlier devices share the writer and filename. | 0 | NONE |
| H | Process creation is 24 hours and one minute after an old write. | 0 | NONE |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | A longer filename contains the original path | Write only - 401 |

## Native evidence

Run the [source check](preflight.kql) in Defender XDR Advanced Hunting and confirm [field coverage](README.md). Use an approved normal example. Compare WriteTime (returned as Timestamp), RunTime, ReportId, RunReport and HostExe. Check change records and use authorized script or endpoint evidence to determine what ran.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
