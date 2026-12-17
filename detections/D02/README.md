# D02 · New network followed by mailbox access

**P1 · Microsoft Sentinel Logs · Medium review severity · Identity and Messaging**

Correlate a successful background sign-in from a new autonomous system (ASN) with subsequent access by the same Exchange actor.

## Evidence and scope

[Microsoft · EvilTokens](https://www.microsoft.com/en-us/security/blog/2026/09/22/unmasking-eviltokens-getting-to-the-root-of-device-code-phishing/). The follow-on question is whether a valid identity was used to access remote mail. A new ASN cannot establish a stolen session.

ATT&CK context — [T1078.004](https://attack.mitre.org/techniques/T1078/004/), [T1114.002](https://attack.mitre.org/techniques/T1114/002/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Entra ID connector for [AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs). Microsoft 365 connector with Exchange audit in [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Verify [MailItemsAccessed](https://learn.microsoft.com/en-us/purview/audit-log-investigate-accounts) entitlement, audit scope and actual delivery.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Check success labels and correlation coverage. If there are no usable IPs or apps, defer this rule. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Confirm organization ID, user principal name (UPN), ASN, result labels and client app IDs across both feeds. Normalize aliases upstream. Use a workspace with one consistent tenant mapping.
4. Sentinel hourly. Read 14 days, reserving the last 2 hours for activity. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs), [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity).

## Match and triage

**Trigger.** New user ASN, at least 3 earlier active days on one ASN, then mail access within 30 min with matching IP or app. Medium. History reduces cold starts.

**Correlation and duplicate handling.** Group by Org, U, OfficeId and MailTime (returned as TimeGenerated). Preserve mailbox owner separately from the actor.

**Alert policy.** [Sentinel preview template](rule.yaml) · High · 1h / 14d (frequency / history). Trigger if more than zero rows remain. Require IPMatch in addition to the native hunt conditions. App-only cases remain available for manual review.

**Expected legitimate cases.** VPN changes, carrier reassignment, Outlook synchronization and authorized delegates.

**Tuning.** If common apps dominate, require IPMatch or a second independent signal. Investigate unmatched formats before relaxing the tenant or actor join.

**Limitations.** An app-only match can be coincidental. Audit aggregation, shared addresses and late arrival can obscure the chain. This cannot prove token replay.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Compare the sign-in ASN with corporate VPN records. Resolve IP-only and app-only links separately and check any delegated session.
2. Check mailbox owner, delegation, client and surrounding activity. A mail access record does not establish which content a person read.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Identity and Messaging. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 2 raw findings. Native execution and alert delivery are unverified.
