# D12 · Purple Team validation

**Simulated validation only.** Correlate labeled downloads with an allowed gateway upload to an unapproved AI destination. A matching timeline supports investigation. It cannot identify the uploaded content.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. It defines 24 synthetic downloads and eight mock gateway events. The lab-label, ai.invalid host and gateway mappings are examples. No file is opened or transferred.
2. Run the whole file. Require at least three distinct file IDs in 15 minutes and a qualifying upload within 30 minutes of the newest download in that group.
3. Compare B with C and D. B reaches both boundaries. C exceeds the upload delay. D exceeds the download interval. E repeats an existing file ID.
4. Check F, G and H. A blocked transfer or a conflicting known device must drop out. A missing gateway ID can still produce a lower-confidence user-only finding.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Separate device-linked and user-only findings

The case comes from the first character of the synthetic user. Values show upload time, distinct file count and device evidence. The word linked refers only to matching device identifiers.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Three files at 11:00, 11:04 and 11:09. Allowed upload at 11:20. | 1 | 11:20 3 linked |
| B | Last file at 11:15. Upload exactly 30 minutes later. | 1 | 11:45 3 linked |
| C | Upload 31 minutes after the third file. | 0 | NONE |
| D | Three downloads span 16 minutes. | 0 | NONE |
| E | Three events represent only two file IDs. | 0 | NONE |
| F | The gateway records a blocked action. | 0 | NONE |
| G | Both device identifiers exist but conflict. | 0 | NONE |
| H | The gateway device ID is absent. The user and time still match. | 1 | 11:20 3 user-only |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 3 total raw findings. A should show Dest ai.invalid, GatewayId device-a and Bytes 2048. B should have FirstDownload 11:00 and Anchor 11:15. For H, GatewayId must be empty even though Machines includes device-h.

**Fail.** Fail if the blocked transfer qualifies, three events for two files meet the threshold, conflicting identifiers match or the missing-ID case is labeled linked. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Inspect uploads, files and eligible. Confirm the mapping of the gateway action and event class. Before declaring disclosure, require authorized content-level evidence or a destination receipt linked to the file.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. Use the Microsoft 365 connector for SharePoint or OneDrive [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity) and [CEF via AMA](https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-overview) for [CommonSecurityLog](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/commonsecuritylog). Confirm labels, file IDs, normalized user, destination, transfer class, action and byte count. Match device IDs only if they share a reliable namespace. For a native hunt select three hours. Review uploads from the last two hours and up to 45 preceding minutes of downloads. Scope the query to one organization.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Also check FileDownloaded events for populated SensitivityLabelId and OfficeObjectId. Confirm upload status with the gateway owner. Generic web traffic and byte counts alone are insufficient. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Approved research, unrelated personal browsing, sync activity and sanctioned projects using another service endpoint. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Confirm label coverage. Set exact destination hosts by policy and validate gateway class semantics. Never equate generic POST traffic with a successful upload. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
