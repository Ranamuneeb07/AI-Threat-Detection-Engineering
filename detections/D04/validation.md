# D04 · Purple Team validation

**Simulated validation only.** Follow a simulated file from a rare updater write to a later logon and process event. The file path and process labels exist only as text. Do not create files, shortcuts or startup entries.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql` in lab Logs. It provides 13 file events, eight logons and seven process events. The writer list contains only lab-updater.exe. No process is started.
2. Check A and B. The normal write is at 11:20, the logon at 11:25 and the process at 11:30 or 11:35. B has two earlier devices with the same writer and filename.
3. Check C and D. The path still exists in the input, but a late process or a different logon ID must leave the recent write visible without execution evidence. E has an unmapped shortcut.
4. Check F through H. Compare the two 24-hour boundary tests and the earlier fleet count. Inspect the original write time alongside RunTime.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Preserve write-only evidence

Expected values contain Finding, UTC RunTime and the write ReportId. A dash indicates no matched run. Each case is isolated by DeviceId.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Process five minutes after a matching logon. | 1 | Path seen at logon 11:30 401 |
| B | Process exactly ten minutes later. Two prior devices. | 1 | Path seen at logon 11:35 402 |
| C | Process eleven minutes after logon. | 1 | Write only - 403 |
| D | Process has logon ID 89. The logon has LogonId 88. | 1 | Write only - 404 |
| E | Recent .lnk write without a verified target. | 1 | Resolve shortcut - 405 |
| F | Execution exactly 24 hours after the previous day’s write. | 1 | Path seen at logon 11:30 406 |
| G | Three earlier devices share the writer and filename. | 0 | NONE |
| H | Execution is 24 hours and one minute after an old write. | 0 | NONE |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 6 total raw findings. A must retain write ReportId 401 and RunReport 501. For F, Timestamp is 9 December at 11:30 and RunTime is 10 December at 11:30. C, D and E must have no RunReport. H is too old to qualify as a recent write.

**Fail.** Fail if a mismatched session gets credit, recent unmatched writes vanish, the shortcut is marked executed or the three-device cutoff is ignored. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Check full path normalization, session identity, startup folder shape and the two time limits independently. In live triage, verify the file version and confirm the command actually executed the target.

## Native telemetry and handoff

1. Switch to Defender XDR Advanced Hunting. Defender XDR Advanced Hunting with onboarded Windows endpoints. Review [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table) for the writer and path, [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table) for the session and [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) for the host, command line and report ID. In Advanced Hunting, select 16 days. Inspect 25 hours of writes against 14 earlier days. Keep writes or first matching executions in the last hour. A candidate may have no execution.
2. Run [preflight.kql](preflight.kql). Run this check in Defender XDR. Use existing approved records to confirm DeviceId, AccountSid and LogonId across logon and process events. A filename or command-line reference alone cannot prove successful script execution. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Legitimate sign-in scripts, endpoint management agents and a newly staged release. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Check updater path, signature and release ID before exempting a file. Increase 24 hours only with corresponding scan and history changes. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
