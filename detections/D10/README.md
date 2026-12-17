# D10 · New caller reading multiple vault secrets

**P2 · Microsoft Sentinel Logs · High review severity · Cloud platform**

Identify a caller not seen reading secrets on this vault during the comparison window. Count distinct secret names without exposing names or values in results.

## Evidence and scope

[Google and Mandiant · agentic abuse](https://cloud.google.com/blog/topics/threat-intelligence/from-prompting-to-autonomy-the-evolution-of-adversarial-ai). An Azure adaptation of the credential exposure risk. The investigators did not establish Azure Key Vault use in this case.

ATT&CK context — [T1555.006](https://attack.mitre.org/techniques/T1555/006/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Key Vault diagnostic settings, AuditEvent in resource-specific [AZKVAuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs) sent to the Sentinel workspace. Validate [identity claims](https://learn.microsoft.com/en-us/azure/key-vault/general/logging). AzureActivity alone cannot supply SecretGet records.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Compare rows with usable claims to total successful reads. Check the actual object ID keys in a restricted sample. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Check HttpStatusCode, claim layout and vault resource ID. The query handles nested objectidentifier, nested oid or top-level oid. Count missing identities separately.
4. Sentinel hourly. Read 14 days, reserving the last two hours for recent activity. Prior history excludes the latest two hours so successive hourly scans overlap. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [AZKVAuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs).

## Match and triage

**Trigger.** At least 5 distinct names in 10 rolling minutes for a new caller and vault pair. High review priority. Versions and retries do not add names.

**Correlation and duplicate handling.** Group by Vault, Caller and Anchor. Caller is an object ID. Resolve whether it represents a user or service principal. Counts cap at 100.

**Alert policy.** [Sentinel preview template](rule.yaml) · High · 1h / 14d (frequency / history). Trigger if more than zero rows remain. Use the native match. Confirm workload identities, vault history and actual diagnostic delivery.

**Expected legitimate cases.** Application deployment, disaster recovery, identity rotation or a new backup service.

**Tuning.** Compare by vault function. Lower the threshold for high-value stores. Route a single critical secret read to a separate policy. Guard against new vaults with no history.

**Limitations.** It misses returning readers and unidentified callers. Busy new readers can generate large intermediate joins. Measure cost per vault.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Resolve the caller object to a workload or user. Check deployments, approved rotation and vault scope before requesting remediation.
2. Confirm the deployment owner and workload identity. Review downstream use and coordinate rotation for verified exposure.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Cloud platform. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 3 raw findings. Native execution and alert delivery are unverified.
