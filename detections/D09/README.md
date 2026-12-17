# D09 · Sensitive delegated scope or app role

Surface newly added textual permissions and resolve opaque roles only with reliable identity context.

**Microsoft Sentinel Logs** · P2 · Medium review · Identity governance

## Data sources

[AuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/auditlogs). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Compare old and new tokens on successful grant events. Keep target and actor separate from the application. For a role GUID resolve an event-specific binding, then look up the role on the precise resource service principal. Unknown IDs stay in the manual queue. Only bound pairs can be exempted.

[Native query](query.kql) · Lookback / cadence **1h / 15m** · ATT&CK [T1098.003](https://attack.mitre.org/techniques/T1098/003/).

## Deployment status

[Scheduled preview](rule.yaml) · Medium. Exclude unresolved roles and missing tenant or target. Six eligible fixture rows including textual review leads. No live validation recorded.

Use lowercase bindings keys tenant|audit-id|target-id with client and resource object IDs from independently verified assignments. Key roleNames by tenant|resource-sp|role-guid. Key approved by tenant|client-sp|resource-sp|operation|permission. See test.json for inert examples.

## Investigation and limitations

Resolve principalId, resourceId and appRoleId against Entra. Verify whether the grant is delegated or application-wide, who approved it and which activity followed. Confirm effective access before revocation.

An empty catalog cannot resolve GUIDs. Audit shapes vary. A textual grant may be visible without reliable parties. T1098.003 applies most directly to roles. A delegated scope requires separate interpretation.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 6 expected findings before alert filters.

D is a fully bound exception. F resolves a synthetic GUID to mail.send. A changed tenant must produce Resolve role. G yields two permissions.
