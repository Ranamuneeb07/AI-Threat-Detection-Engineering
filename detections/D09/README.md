# D09 · Sensitive application permission added

**P2 · Microsoft Sentinel Logs · Medium review severity · Identity governance**

Detect newly added high-impact mail, file or site permission strings in successful Entra audit events. Device-code approval and application consent are different mechanisms.

## Evidence and scope

[Microsoft · EvilTokens](https://www.microsoft.com/en-us/security/blog/2026/09/22/unmasking-eviltokens-getting-to-the-root-of-device-code-phishing/). An adjacent persistence scenario. Device authorization does not grant an application role. T1098.003 is strongest for added roles. Review delegated scopes separately.

ATT&CK context — [T1098.003](https://attack.mitre.org/techniques/T1098/003/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Microsoft Entra ID connector, [AuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/auditlogs) and [application management events](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-audit-activities). Maintain an application inventory, resource permission catalog and approved changes.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Inspect exact property names and value shapes for all three operations. Extend mappings after review. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Inspect [modified properties](https://learn.microsoft.com/en-us/entra/architecture/security-operations-applications). The key uses the audited target, which can be a resource instead of the client. Keep approved empty unless the target identifies one unambiguous client and resource context.
4. Sentinel every 15 min. Query 1 hour. Aggregate actors and audit IDs for each target and permission. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [AuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/auditlogs).

## Match and triage

**Trigger.** One newly added watched value outside approved grants. Medium. Prioritize tenant-wide consent or an unrecognized publisher.

**Correlation and duplicate handling.** Group on GrantKey and audit IDs. Resolve client, resource, grantee and permission type in Entra before identifying the affected service principal.

**Alert policy.** [Sentinel preview template](rule.yaml) · Medium · 15m / 1h (frequency / history). Trigger if more than zero rows remain. Use the native match. Confirm tenant-specific property names and resource roles.

**Expected legitimate cases.** Approved migrations, new enterprise integrations and consent renewals without old values.

**Tuning.** Align exact scope names with approved APIs. Review GUID-only events separately using the resource app role definitions. Never allow an entire publisher.

**Limitations.** Only textual values in four named properties are covered. Some consent events lack an old value. GUIDs and scopes outside the explicit watch list are missed. Verify the precise grant.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Compare the effective grant before and after the event. Resolve the resource API, actual client, publisher and approving identity.
2. Check grant scope and actual downstream API use. Revoke only an independently confirmed unauthorized grant under the incident process.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Identity governance. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 5 raw findings. Native execution and alert delivery are unverified.
