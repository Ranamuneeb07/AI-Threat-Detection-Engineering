# D03 · External forwarding configuration

Identify newly configured external routes and unresolved recipients.

**Microsoft Sentinel Logs** · P1 · Medium review · Messaging

## Data sources

[OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Read successful Exchange configuration changes. Expand forwarding values from arrays or delimited lists and classify each token. Match accepted domains exactly. Compare current routes with the older part of a seven-day scan. Alert on new external configurations only.

[Native query](query.kql) · Lookback / cadence **7d / 1h** · ATT&CK [T1114.003](https://attack.mitre.org/techniques/T1114/003/).

## Deployment status

[Scheduled preview](rule.yaml) · High. New external route only. Two eligible fixture rows after domain configuration. No live validation recorded.

Replace example.invalid with all lowercased accepted domains. An empty or default inventory blocks new-route classification. Set approved only for verified org|target|recipient routes. Keep ReviewValue in restricted evidence.

## Investigation and limitations

Resolve rule objects and groups in Exchange. Preserve settings and inspect policy plus message trace for the actual destination. Exceptions include shared queues and approved migrations.

The parser handles common SMTP forms. Quoted separators, aliases and nested groups may require manual resolution. A successful configuration change is not delivery evidence.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 4 expected findings before alert filters.

Check B for a prior route, D for an unresolved directory value and H for an external member of a mixed list. The variant adds a second manual row.
