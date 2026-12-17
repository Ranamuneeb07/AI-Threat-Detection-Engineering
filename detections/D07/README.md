# D07 · Rapid discovery under a common process

Find rare combinations of user, group, host and network queries.

**Defender XDR Advanced Hunting** · P2 · Medium review · Endpoint operations

## Data sources

[DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Use argument-aware categories under one device, SID and direct parent. Also link one observed cmd or PowerShell wrapper created within five minutes. Require three categories in five minutes, with one seen on fewer than three prior days for that device, SID and immediate parent image. Return the earliest qualifying window per tree.

[Native query](query.kql) · Lookback / cadence **15d / 1h** · ATT&CK [T1033](https://attack.mitre.org/techniques/T1033/), [T1087](https://attack.mitre.org/techniques/T1087/), [T1069](https://attack.mitre.org/techniques/T1069/), [T1082](https://attack.mitre.org/techniques/T1082/), [T1016](https://attack.mitre.org/techniques/T1016/).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Use 15 days of endpoint process records, with the latest 90 minutes as the active interval. Verify utility names and distinguish admin inventory from ordinary endpoints.

## Investigation and limitations

Inspect Parent, Tree, Anchor, Kinds and Rare against support schedules. Check D08 for subsequent remote activity. Compare direct and wrapper paths before merging cases.

Some utilities can perform several actions. Names and selected arguments are an approximation. Deep chains, APIs and incomplete process data are missed. Busy parents increase join cost.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 4 expected findings before alert filters.

G requires a recorded wrapper. H contains four categories. The variants remove the wrapper and replace one network query with a configuration change.
