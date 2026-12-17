# D01 · Device-code authorization outside inventory

Separate unexpected authorizations from incomplete sign-in records.

**Microsoft Sentinel Logs** · P1 · Medium review · Identity

## Data sources

[SigninLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/signinlogs), [AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Successful deviceCode events in [stopAt − 30m, stopAt) group by tenant, object ID, app and a fixed UTC quarter-hour. A repeated record ID counts once per group. Missing event or entity IDs produce a coverage row. The alert admits only complete, non-exempt groups.

[Native query](query.kql) · Lookback / cadence **30m / 15m** · ATT&CK [T1528](https://attack.mitre.org/techniques/T1528/).

## Deployment status

[Scheduled preview](rule.yaml) · Medium. Outside inventory only. Five eligible fixture rows after inventory configuration. No live validation recorded.

Populate approved with lowercase tenant|user-object|app triples. Keep inventoryReady false until Identity reviews the list, including owners and expiry. An empty but enabled inventory treats every complete triple as unexpected.

## Investigation and limitations

Check session intent by a known channel and trace the original sign-in ID into mailbox activity. Meeting-room devices and authorized command-line clients are common exceptions.

A success does not establish token theft. Adjacent lookbacks overlap. Reconcile record IDs across runs, even if a bucket gains later events.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 6 expected findings before alert filters.

Inspect H for Incomplete identity and F for an included lower boundary. The variant moves F to the excluded upper edge.
