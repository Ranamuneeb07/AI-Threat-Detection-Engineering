# D02 · Purple Team validation

**Simulated validation only.** Test a new network followed by mailbox access by the same tenant and actor. Either an IP match or a client application match can qualify. The two signals carry different confidence.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. The file contains 31 sign-ins and eight mail records. It models earlier successes on ASN 64501 and a sign-in at 11:00, normally on ASN 64502. No session or mailbox access is performed.
2. Run the complete file. A uses the same IP with a port attached to the mail value. B changes IP but keeps the application and places mail access at exactly 30 minutes.
3. Compare C, D and E. They isolate the time limit, an already familiar network and insufficient user history. F through H break the client, tenant or event order.
4. Inspect the two raw rows. Confirm the actor, resource owner and OfficeId separately. Capture IPMatch and AppMatch in the exercise record.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Separate network novelty from mail evidence

Each result shows OfficeId, the matching client attribute and the UTC mail time. Case letters come from the Entra user ID. The recent sign-in is at 11:00.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Mail at +10 min. Same IP after port removal. Different app. | 1 | A5 IP 11:10 |
| B | Mail at +30 min. Same app. Different IP. | 1 | B5 APP 11:30 |
| C | Mail at +31 min. Same IP. | 0 | NONE |
| D | Current ASN already appears in history. | 0 | NONE |
| E | Only two earlier active days. | 0 | NONE |
| F | Neither the app nor the IP matches. | 0 | NONE |
| G | Matching user in a different organization. | 0 | NONE |
| H | Mail occurs one minute before the sign-in. | 0 | NONE |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 2 total raw findings. A should have SignInId A4, OfficeId A5, IPMatch=true and AppMatch=false. The normalized MailIP is 192.0.2.10. B should have SignInId B4, IPMatch=false and AppMatch=true. Both use ASN 64502.

**Fail.** Fail if an app-only match is silently dropped, the 30-minute boundary fails, a cold-start user qualifies or mail from another tenant joins. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Compare login and audit times, tenant normalization, actor UPN and the number of prior days on the same ASN. An app-only match can reflect routine synchronization. Verify the session before escalation.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. Use the Entra ID connector for [non-interactive sign-ins](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs) and Microsoft 365 connector for Exchange [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Verify [MailItemsAccessed](https://learn.microsoft.com/en-us/purview/audit-log-investigate-accounts) is collected. Check actor UPN, tenant, ASN, client app, IP, result, mailbox owner and audit ID. For the scheduled rule, scan 14 days hourly. Reserve the most recent two hours for the sequence. Require activity on at least three prior UTC days on one ASN.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Compare a historical actor and organization with the Entra fields. Aggregated mail access events do not show whether a person read a particular message. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — VPN changes, carrier reassignment, Outlook synchronization and authorized delegates. Classify matches and document the reviewed denominator.
4. In a separate replay copy, replace the scoring block with `ptHits | where IPMatch| count`. Expect 1 eligible result rows. In an isolated scheduled pilot, one or more eligible rows cross the configured threshold. Verify grouping and duplicates separately.
5. If common apps dominate, require IPMatch or a second independent signal. Investigate unmatched formats before relaxing the tenant or actor join. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
