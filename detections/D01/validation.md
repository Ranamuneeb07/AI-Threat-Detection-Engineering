# D01 · Purple Team validation

**Simulated validation only.** Verify that a successful device-code authorization outside a narrow exception produces a reviewable result. Confirm that duplicates collapse within a fixed 15-minute interval.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql` in lab Logs. The two synthetic sources contain 11 records. Approved triples are lab|b|app-a and lab|d|app-a. No actual sign-in or device code is involved.
2. Run the complete file. Compare A with B and D. A repeats one event ID across feeds, B has an exact approval and D changes only the application relative to its approved triple.
3. Inspect E on both sides of 11:45 UTC. The query uses [fixed time bins](https://learn.microsoft.com/en-us/kusto/query/bin-function). Activity one minute apart can produce two rows. F occurs exactly at the excluded lower edge of the 30-minute scan.
4. Open ptHits in the second copy and verify Pair, Slice and Records. Preserve the original event IDs when checking for duplicate incidents.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Group the right user and application

The expected value contains the UTC slice start, application and number of distinct sign-in record IDs. The case letter is UserId.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Two IDs across both feeds. One ID repeats at 11:48. | 1 | 11:45 app-a 2 |
| B | Exact tenant, user and app exception. | 0 | NONE |
| C | Failed authorization at 11:50. | 0 | NONE |
| D | User D has approval for app-a only. Event uses app-b. | 1 | 11:45 app-b 1 |
| E | Successes at 11:44 and 11:45. | 2 | 11:30 app-a 1 / 11:45 app-a 1 |
| F | Success at exactly 11:30. | 0 | NONE |
| G | Successful OAuth flow without device code. | 0 | NONE |
| H | Device-code success with no app ID. | 0 | NONE |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 4 total raw findings. A should show Pair lab|a|app-a, FirstSeen 11:48 and TimeGenerated 11:49. Records contains A1 and A2 in either order. E must produce two different Slice values. The query does not promise array order.

**Fail.** Fail if D disappears under a user-wide exception, A returns duplicate rows, E merges into one slice or an incomplete or failed event qualifies. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Check the success code, lowercase exception key, tenant identifier, time filter and event IDs before adjusting any threshold. Confirm user intent through a known channel in a real investigation.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. The [Microsoft Entra ID connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-azure-active-directory) supplies [SigninLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/signinlogs) and [AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs). Check AuthenticationProtocol, ResultType, AADTenantId, UserId, AppId, Id, IPAddress and TimeGenerated. For the scheduled rule, review 30 minutes every 15 minutes. Confirm sign-in ingestion entitlement. A blocked authorization flow may legitimately yield no successful examples.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Confirm both feeds and inspect a permitted historical sample if available. A zero count for device codes does not establish a connector failure. Do not weaken Conditional Access to obtain a sample. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Meeting-room accounts, device enrollment and approved command-line clients. Classify matches and document the reviewed denominator.
4. In a separate replay copy, replace the scoring block with `ptHits | count`. Expect 4 eligible result rows. In an isolated scheduled pilot, one or more eligible rows cross the configured threshold. Verify grouping and duplicates separately.
5. Scope exceptions to exact triples with an owner and expiry. Review the same user across adjacent slices. Missing tenant or object IDs are excluded. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
