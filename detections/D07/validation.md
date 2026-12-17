# D07 · Purple Team validation

**Simulated validation only.** Validate the difference between many related process events and a burst spanning several discovery categories. Only the recorded process metadata is evaluated.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. The 42 synthetic process rows represent user, host, network and group categories. Recent activity starts at 11:00. No utilities are run.
2. Run the complete query. A and B span four and five minutes. C takes six minutes. D changes the parent key and E repeats the host category instead of adding a third category.
3. Compare F and G. All three categories occurred on three earlier days in F. Only the network category has fewer than three earlier days in G.
4. Inspect H in ptHits. Four distinct categories fit inside one five-minute window. Confirm that grouping by the parent process retains a single result.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Require category diversity and rarity

The expected fields are the UTC time of the last event in the selected window, the number of distinct Kinds and the number of Rare categories. DeviceId identifies the case.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Three categories over four minutes with no history. | 1 | 11:04 3 3 |
| B | Third category appears at exactly five minutes. | 1 | 11:05 3 3 |
| C | Third category appears at six minutes. | 0 | NONE |
| D | Third category belongs to another parent process. | 0 | NONE |
| E | Three events cover only two categories. | 0 | NONE |
| F | Each category appears on three earlier days. | 0 | NONE |
| G | Only network has two previous days. The other two have three. | 1 | 11:04 3 1 |
| H | A fourth category appears at minute five. | 1 | 11:05 4 4 |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 4 total raw findings. A must have Anchor 11:00, Timestamp 11:04 and Tree tree-A. G must contain network as its only Rare value. H must contain users, hosts, network and groups. Ignore array order.

**Fail.** Fail if event count substitutes for distinct categories, two parent keys merge, a familiar three-day history passes or the five-minute boundary is lost. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Inspect discovery and enriched. Compare the filename used for history with the start key used for live grouping. Review asset age and known management activity before tuning.

## Native telemetry and handoff

1. Switch to Defender XDR Advanced Hunting. Defender XDR needs [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) on onboarded Windows devices. Check DeviceId, AccountSid, InitiatingProcessUniqueId, InitiatingProcessFileName, FileName, ProcessCommandLine and Timestamp. Select 15 days. The current period is 90 minutes. Compare with the preceding 14 days. A category is rare if it appears on fewer than three previous UTC days for the same device, account and parent filename.
2. Run [preflight.kql](preflight.kql). Run in Defender XDR. Verify that the same process keys can be followed on a known managed workstation. A device with little history can make ordinary processes appear rare. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Inventory scans, troubleshooting bundles and authorized security assessments. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Compare like device roles. For new devices require stronger corroboration or D08. Add a scoped exception by approved parent, asset group and expiry. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
