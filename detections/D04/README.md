# D04 · Startup writes and script arguments

Distinguish a file write, an exact path argument and an interpreter file argument.

**Defender XDR Advanced Hunting** · P1 · Medium review · Endpoint engineering

## Data sources

[DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table), [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table), [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Find a configured writer and startup filename seen on at most two prior devices. Within 24 hours match a later interactive logon, then a process within ten minutes on the same device, SID and logon ID. Parse Windows arguments and retain the write even without a launch in the last hour if the write itself is recent.

[Native query](query.kql) · Lookback / cadence **16d / 1h** · ATT&CK [T1547.001](https://attack.mitre.org/techniques/T1547/001/), [T1195.002](https://attack.mitre.org/techniques/T1195/002/).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Set writers from the actual release inventory. Resolve shortcut paths in links using reviewed lowercase targets. Inspect path normalization and process command capture.

## Investigation and limitations

Compare WriteTime (returned as Timestamp), RunTime, ReportId, RunReport and HostExe. Check change records and use authorized script or endpoint evidence to determine what ran.

A -File argument supports attempted invocation. A process start cannot demonstrate successful script completion. Relative paths, other interpreters and offline logons can be missed.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 6 expected findings before alert filters.

A is a file argument. B is only a path argument. E is an unresolved shortcut. The altered filename in the variant must leave a write without a process link.
