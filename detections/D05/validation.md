# D05 · Purple Team validation

**Simulated validation only.** Test whether a synthetic alert can be linked to one process and a new public destination. No credential material, executable content or network connection is involved.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. It contains eight alerts, eight evidence rows, ten process events and ten network events. All command lines are inert identifiers. Public is a synthetic category assigned to documentation addresses.
2. Run the entire file. The primary process starts at 11:20. The alert is recorded at 11:35. A direct child in A starts at 11:22 and connects at 11:28. Do not start the 15-minute window at alert creation.
3. Compare B and C at minutes 15 and 16. Review D’s exact 14-day history boundary. E through G break process attribution. H supplies two connections to the same destination.
4. Run ptHits and inspect the process keys, network timestamp and network report ID. A valid child must keep the original root key.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Require defensible process attribution

Each expected value contains the network process key, UTC connection time and network report ID. The case identifier is AlertId. The clock starts at 11:20.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | A direct child connects at minute 8. | 1 | child-A 11:28 601 |
| B | The root connects at exactly minute 15. | 1 | root-B 11:35 602 |
| C | The root connects at minute 16. | 0 | NONE |
| D | The same destination was seen exactly 14 days before the start. | 0 | NONE |
| E | The connection comes from an unrelated process key. | 0 | NONE |
| F | Two roots match the evidence command and hash. | 0 | NONE |
| G | Evidence hash differs from the process hash. | 0 | NONE |
| H | Two valid contacts at minutes 8 and 9 share one destination. | 1 | root-H 11:28 608 |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 3 total raw findings. A must show RootKey root-A, NetKey child-A, Dest sink.invalid and ReportId 601. B must be a root match. For H keep the first event, report 608 at 11:28, and discard report 708 at 11:29.

**Fail.** Fail if F yields a row despite two plausible start keys, an unrelated process qualifies, D is classified as new, or H duplicates the same destination. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Return roots after its definition in a scratch copy, then inspect tree and candidates in turn. Confirm category, device, command, hash, key and timing. A connection does not establish that any credential was transferred.

## Native telemetry and handoff

1. Switch to Defender XDR Advanced Hunting. Defender XDR [AlertInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertinfo-table) and [AlertEvidence](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertevidence-table) plus [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) and [DeviceNetworkEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkevents-table). Require device ID, process evidence, start keys and destination. Validate SHA1 when the evidence supplies it. In Advanced Hunting, select 16 days. Inspect alerts from the last day, matching process starts up to two hours before each alert. Check destinations for the 14 days preceding that start.
2. Run [preflight.kql](preflight.kql). Run in Defender XDR. Verify the category and entity names. Check a historical process and network key separately. Never trigger a real credential alert just to populate this test. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Security tools, endpoint response utilities, newly deployed software and rotating service endpoints. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Validate category and hash coverage first. Tune known tool plus destination combinations. Review ambiguous processes separately instead of joining solely on device. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
