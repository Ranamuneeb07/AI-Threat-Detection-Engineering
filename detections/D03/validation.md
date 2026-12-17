# D03 · Purple Team validation

**Simulated validation only.** Distinguish an unapproved external destination from a repeated change, internal delivery, a removed setting or a directory alias. No test sends or redirects mail.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. The nine audit rows use lab.invalid as the accepted domain. The only approved external route belongs to e@lab.invalid. These values apply only to the simulation.
2. Run the full replay. Compare A with B. B has the same route at 10:00 and 11:50. Exactly 10:00 belongs to the earlier period, so B is a repeat.
3. Compare D and H. D has a directory alias without a searchable address. H combines an internal address and an external address in one redirect value.
4. Inspect ptHits for Actor, Target, Recipient, Earlier and Route. No mailbox changes, messages or live forwarding tests are needed.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Classify each forwarding change

Read the status and destination together. The case identifier is OfficeId. The historical row B0 supplies context and must not appear as a current finding.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | New-InboxRule adds an external ForwardTo address. | 1 | New external route red@outside.invalid |
| B | Set-Mailbox repeats the same route after a prior change. | 1 | Repeated external change red@outside.invalid |
| C | Recipient is in lab.invalid. | 0 | NONE |
| D | ForwardingAddress holds an unresolved directory alias. | 1 | Resolve manually unresolved |
| E | Exact approved route for mailbox E. | 0 | NONE |
| F | Exchange reports a failed operation. | 0 | NONE |
| G | The forwarding value is empty. | 0 | NONE |
| H | RedirectTo contains one internal and one external address. | 1 | New external route red@outside.invalid |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 4 total raw findings. A should have Route lab|a@lab.invalid|red@outside.invalid and no Earlier value. B must show Earlier at 10:00. D should remain a manual task. H must yield only the external address.

**Fail.** Fail if D is called external or disappears, an internal or approved destination is flagged, or B is reported as new. Configure domains indicates invalid test settings. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Check the JSON array shape, Name and Value casing, domain list, exact target and route. A configuration event cannot prove successful mail delivery. Check message trace separately if investigating a real case.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. Microsoft 365 connector with Exchange audit in [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Check Parameters, Operation, ResultStatus, UserId, MailboxOwnerUPN, OfficeObjectId, OfficeId and tenant fields. Ask Messaging for its accepted domains and [forwarding policy](https://learn.microsoft.com/en-us/defender-office-365/outbound-spam-policies-external-email-forwarding). For the scheduled rule, scan seven days hourly. Changes from the latest two hours are current. The earlier part of the seven-day range is the comparison period.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Compare actual parameter names with the five names in the detection. Where the audit log contains only directory references, confirm that Messaging can resolve them. Do not display external addresses in a shared ticket. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Approved case forwarding, shared service mailboxes and reapplication of an existing rule. Classify matches and document the reviewed denominator.
4. In a separate replay copy, replace the scoring block with `ptHits | where Status == "New external route"| count`. Expect 2 eligible result rows. In an isolated scheduled pilot, one or more eligible rows cross the configured threshold. Verify grouping and duplicates separately.
5. Allow only a verified tenant, target and recipient combination. Check both hidden rules and mailbox-level settings. Preserve repeat changes for investigation. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
