# D10 · Purple Team validation

**Simulated validation only.** Test whether five distinct secret names are read successfully by a caller with no prior successful reads on the same vault during the comparison period.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. The 42 audit records contain fictitious vault paths and object IDs. No secret values are present and the query makes no vault call.
2. Run the query. A uses the full object identifier claim. B has a top-level oid and reaches five names at exactly ten minutes. C crosses the boundary by one minute.
3. Compare D through G. Versions of one name must count once. A successful earlier read, a failed fifth read or a missing caller ID should suppress the candidate.
4. Inspect H in ptHits. Its earlier read belongs to another vault, so the current caller is new to lab-vault. Check the final column list before sharing any results.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Count names instead of versions

The last letter of the synthetic caller ID identifies the case. The score shows Anchor, the final successful read time and DistinctSecrets. The result must omit secret names and values.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Five distinct names over eight minutes. | 1 | 11:20 11:28 5 |
| B | Five names within exactly ten minutes. | 1 | 11:20 11:30 5 |
| C | Fifth name arrives at minute 11. | 0 | NONE |
| D | Five different versions of one secret. | 0 | NONE |
| E | A successful read by the same caller on the same vault at 10:00. | 0 | NONE |
| F | The fifth request returns HTTP 403. | 0 | NONE |
| G | Five reads have no usable caller ID. | 0 | NONE |
| H | Same caller has a prior read on a different vault. | 1 | 11:20 11:28 5 |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 3 total raw findings. A should show Caller lab-a and Vault lab-vault. B must end at 11:30. H must keep lab-h despite the earlier event on other. Confirm that neither RequestUri nor the intermediate Names field appears.

**Fail.** Fail if versions inflate the count, a failure is counted, another vault suppresses H, an unidentified caller qualifies or the final output exposes paths or names. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Check the object ID mapping and the vault key first. Compare the parsed name with the version boundary using only the synthetic rows. Track missing identities separately in production.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. Route Azure Key Vault AuditEvent diagnostics to the resource-specific [AZKVAuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs) table. Check [identity claims](https://learn.microsoft.com/en-us/azure/key-vault/general/logging), _ResourceId, RequestUri, OperationName, HttpStatusCode and CallerIpAddress. Management activity alone cannot establish a read. For Sentinel, review 14 days hourly. The latest two hours contain candidates. Earlier successful reads establish caller history. Count unique names in a rolling ten-minute window.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Claims counts nonempty claim objects and IDs checks a top-level oid. Confirm the nested key separately on authorized metadata. Do not copy secret paths into a shared ticket. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Application deployment, disaster recovery, identity rotation or a new backup service. Classify matches and document the reviewed denominator.
4. In a separate replay copy, replace the scoring block with `ptHits | count`. Expect 3 eligible result rows. In an isolated scheduled pilot, one or more eligible rows cross the configured threshold. Verify grouping and duplicates separately.
5. Compare by vault function. Lower the threshold for high-value stores. Route a single critical secret read to a separate policy. Guard against new vaults with no history. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
