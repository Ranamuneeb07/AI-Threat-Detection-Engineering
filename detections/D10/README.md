# D10 · Vault secret-read burst

Find both first-seen readers and established workloads accessing unfamiliar names.

**Microsoft Sentinel Logs** · P2 · High review · Cloud platform

## Data sources

[AZKVAuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Use two active hours inside a 14-day scan. Expand each deduplicated read into at most 11 minute-aligned candidate windows. Count five distinct names in ten minutes. Returning callers also require three names absent from prior history. Select the earliest qualifying window per vault and object ID.

[Native query](query.kql) · Lookback / cadence **14d / 1h** · ATT&CK [T1555.006](https://attack.mitre.org/techniques/T1555/006/).

## Deployment status

[Scheduled preview](rule.yaml) · High. Five names for a new caller or five with three unseen for a returning caller. Four eligible fixture rows. No live validation recorded.

Enable resource-specific AuditEvent diagnostics. Check claim paths and history depth. Tune by vault role and maintain a separate policy for single critical reads.

## Investigation and limitations

Check Returning, UnseenNames, Anchor and IPs against a rollout or rotation. Resolve the caller to a person or workload. Keep secret paths and values out of tickets.

The minute grid trades exact arbitrary-second coverage for bounded expansion. Near-ten-minute bursts crossing grid boundaries can fall between windows. Sets cap at 100. Missing history can inflate novelty.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 4 expected findings before alert filters.

E now qualifies as returning with five unfamiliar names. D counts versions once. The variants test a retry and a missing fifth read.
