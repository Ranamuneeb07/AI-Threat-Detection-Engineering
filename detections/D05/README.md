# D05 · Credential alert with new outbound contact

Connect a credential alert to a specific new network destination.

**Defender XDR Advanced Hunting** · P1 · Medium review · Endpoint response

## Data sources

[AlertInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertinfo-table), [AlertEvidence](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertevidence-table), [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceNetworkEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkevents-table). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Join alert and process evidence by AlertId, device and exact command. Require a matching SHA1 when present and one start key in the preceding two hours. Accept the root or its direct child. The connection must follow that process start, fall within 15 minutes of the root and have no matching device destination in the preceding 14 days.

[Native query](query.kql) · Lookback / cadence **16d / 1h** · ATT&CK [T1041](https://attack.mitre.org/techniques/T1041/) (conditional investigation pivot only).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Check the credential category, process entity type, command capture and unique-key coverage. Search 16 days for alerts from the last day plus their history.

## Investigation and limitations

Inspect RootKey, NetKey, ChildTime, network ReportId and proxy logs. Validate security tooling and rotating endpoints. Use transfer records and incident context before assessing disclosure.

The root start is a time proxy. A connection proves neither credential collection nor C2 nor exfiltration. T1041 is only a follow-up hypothesis after independent transfer and channel evidence.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 3 expected findings before alert filters.

F must reject ambiguous roots. H keeps the earliest contact for the same destination. The variant puts the connection before child creation.
