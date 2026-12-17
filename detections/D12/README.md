# D12 · Labeled downloads before an AI upload

Find a confirmed gateway upload near sensitive downloads with consistent tenant, user and machine evidence.

**Microsoft Sentinel Logs** · P3 · Informational review · Data protection

## Data sources

[OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity), [CommonSecurityLog](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/commonsecuritylog). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Require a vendor-specific completion class, allowed action, positive bytes and a listed destination. Join exact normalized organization, UPN and machine identifiers. Require three distinct labeled object URLs within 15 minutes and an upload no more than 30 minutes after the latest qualifying download.

[Native query](query.kql) · Lookback / cadence **3h / 30m** · ATT&CK [T1530](https://attack.mitre.org/techniques/T1530/), [T1567](https://attack.mitre.org/techniques/T1567/).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Replace the five gateway and label settings. Map DeviceCustomString2Label=M365TenantId and DeviceCustomString1Label=M365MachineId from a trusted gateway or enrichment process. The paired values must use the Microsoft 365 namespace. Run the source probe to measure missing keys.

## Investigation and limitations

Verify the completion semantics with the gateway owner. Check individual object IDs against DLP fingerprints or a destination receipt. Handle UPN-only activity separately from this hunt.

Missing or inconsistent keys fail closed. Device and timing agreement cannot show that any specific document was uploaded. Co-timed identical gateway observations may collapse.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 2 expected findings before alert filters.

G has conflicting machines. H has no gateway ID. Both fail. The variants change tenant, remove one file’s ID and restore H’s missing mapping.
