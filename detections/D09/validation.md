# D09 · Purple Team validation

**Simulated validation only.** Identify a newly added high-impact permission in a successful audit record. Test scope changes, explicit approval, aggregation and the limits of matching textual names.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. Nine synthetic audit rows carry old and new permission values. The test approves only target D for the named delegated Mail.Read grant. No application consent or directory change occurs.
2. Run the file. A adds Mail.Read. Compare B, where the permission already exists, C, where the operation fails, and D, where the exact grant is approved.
3. Inspect E and F. A textual application role is visible. An opaque role ID alone produces no match and must be tracked as a detection gap.
4. Compare G with H in ptHits. Two distinct new permissions should generate two rows. Two additions of the same grant should preserve both event IDs in one row.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Distinguish a new permission from a repeated event

The score normalizes TargetId to the uppercase case letter. Each value shows the matched permission and the number of source event IDs. A slash separates distinct findings.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Add Mail.Read to User.Read. | 1 | mail.read 1 |
| B | Mail.Read is present before and after. | 0 | NONE |
| C | The grant operation fails. | 0 | NONE |
| D | Exact target, operation and permission exception. | 0 | NONE |
| E | An app actor adds Files.ReadWrite.All. | 1 | files.readwrite.all 1 |
| F | The new role is an opaque identifier only. | 0 | NONE |
| G | Consent adds two watched permissions in one event. | 2 | mail.send 1 / sites.read.all 1 |
| H | Two events add the same Mail.ReadWrite grant. | 1 | mail.readwrite 2 |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 5 total raw findings. E should list lab-service in Actors. Both rows for G must reference G1. H must retain H1 and H2, FirstSeen 11:35 and TimeGenerated 11:40. Check that its target ID is h.

**Fail.** Fail if an unchanged permission or failed grant alerts, the target-specific exception suppresses A, a permission is lost from G or H yields two findings. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Compare the exact audit property with the parser. Look up opaque roles in the resource permission catalog. A correct zero for F documents a blind spot. It does not make the grant safe.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. Use the [Microsoft Entra ID connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-azure-active-directory) for [AuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/auditlogs). Verify OperationName, Result, InitiatedBy, TargetResources, tenant, target and correlation IDs. Compare [permission property names](https://learn.microsoft.com/en-us/entra/architecture/security-operations-applications) with local examples. For a Sentinel rule candidate, review the previous hour every 15 minutes. Group by tenant, audited target, operation and permission. Do not assume the target always represents the client.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Inspect the observed property names and check the old and new value formats on a restricted sample. A missing property can prevent detection even when an audit event exists. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Approved migrations, new enterprise integrations and consent renewals without old values. Classify matches and document the reviewed denominator.
4. In a separate replay copy, replace the scoring block with `ptHits | count`. Expect 5 eligible result rows. In an isolated scheduled pilot, one or more eligible rows cross the configured threshold. Verify grouping and duplicates separately.
5. Align exact scope names with approved APIs. Review GUID-only events separately using the resource app role definitions. Never allow an entire publisher. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
