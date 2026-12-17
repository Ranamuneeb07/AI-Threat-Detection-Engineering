# D12 · Sensitive downloads followed by an AI upload

**P3 · Microsoft Sentinel Logs · Informational review severity · Data protection**

Correlate labeled file downloads with an allowed upload reported by a gateway. Keep the result as a hunting lead until content evidence links the transfer to a file.

## Evidence and scope

[Google · PROMPTSTEAL](https://cloud.google.com/blog/topics/threat-intelligence/threat-actor-usage-of-ai-tools). Runtime model access and document collection motivated this separate hypothesis. It does not claim that PROMPTSTEAL sent files to an AI provider. T1567 is conditional on transfer evidence.

ATT&CK context — [T1530](https://attack.mitre.org/techniques/T1530/), [T1567](https://attack.mitre.org/techniques/T1567/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Microsoft 365 connector, SharePoint and OneDrive in [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Gateway logs through [CEF via AMA](https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-overview) to [CommonSecurityLog](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/commonsecuritylog). Require actual label IDs and successful upload events.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Verify the gateway event fields. Also check FileDownloaded records for nonempty SensitivityLabelId and OfficeObjectId. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Replace all five example values. Scope to one organization. Use lowercase labels and exact hosts. Require SourceUserName as UPN. Map an identical machine ID only when a reliable crosswalk exists.
4. Hunt every 30 min over 3 hours. Review uploads in the last 2 hours. Only explicit Succeeded, Success or True download results qualify. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity), [CommonSecurityLog](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/commonsecuritylog).

## Match and triage

**Trigger.** At least 3 distinct labeled file URLs in 15 minutes, then an allowed upload within 30 minutes of the last qualifying download. Informational until verified.

**Correlation and duplicate handling.** Group by Org, U, Dest, SourceIP and upload time. GatewayId is optional. If both machine IDs exist, they must match. Otherwise the join is identity and time only.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Approved research, unrelated personal browsing, sync activity and sanctioned projects using another service endpoint.

**Tuning.** Confirm label coverage. Set exact destination hosts by policy and validate gateway class semantics. Never equate generic POST traffic with a successful upload.

**Limitations.** No default upload event class exists across vendors. Bytes are a gateway value, not proof of content. Empty or unfamiliar download success codes are excluded.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Confirm the gateway event means a completed transfer. Seek a content match under authorized DLP access before classifying disclosure.
2. Seek an authorized DLP file match or destination receipt. Record any unresolved identity or device ambiguity before assessing disclosure.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Data protection. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 3 raw findings. Native execution and alert delivery are unverified.
