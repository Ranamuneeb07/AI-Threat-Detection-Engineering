# D06 · Purple Team validation

**Simulated validation only.** Test whether one package installation starts an unexpected global install. A related package.json write strengthens the finding. The release ledger is still needed to establish whether the publication was authorized.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. It contains 17 process rows and seven file rows. The parent time is 11:20. All installer text is a label for parsing. No package is installed.
2. Run the full file. A is a direct child. B uses a shell between the parent and child, with both time windows at their upper bounds. Compare C at minute 11.
3. Review D through F. A missing global flag, a broken parent key and the exact approved package pair must each suppress a result.
4. Inspect ptHits in the second copy. Compare G and H. An absent or late file write should leave the process finding visible, with FirstWrite empty.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Separate an install from its supporting file write

The case key is DeviceId. The expected value shows child time followed by the first qualifying write time. A dash means no matching write.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Direct child at +5 min. Its write follows one minute later. | 1 | 11:25 11:26 |
| B | One shell. Child at +10 min and write ten minutes after the child. | 1 | 11:30 11:40 |
| C | Child arrives 11 minutes after the parent. | 0 | NONE |
| D | Nested install lacks a global flag. | 0 | NONE |
| E | Child points to an unrelated parent. | 0 | NONE |
| F | Exact approved root and tool version pair. | 0 | NONE |
| G | Global child with no manifest write. | 1 | 11:25 - |
| H | The manifest write is 11 minutes after the child. | 1 | 11:25 - |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 4 total raw findings. A must show Root root-A and ToolKey tool-A. B must retain root-B through bridge-B. G and H must have no FirstWrite. Only F has the approved pair pt-root@1.0.0|pt-ok@2.0.0.

**Fail.** Fail if the bridge loses the original root, an unrelated install qualifies, the exception suppresses other tool versions or either missing write erases the child. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Return installs, then parents and pairs. Check extracted version strings, case normalization and process keys. Review the lockfile and authorized build before proposing any release action.

## Native telemetry and handoff

1. Switch to Defender XDR Advanced Hunting. Use Defender for Endpoint in Defender XDR. [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) supplies device, parent and child process keys, file name, command line, timestamp and report ID. [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table) connects a manifest write through the initiating process key. For a native hunt, select two hours. Use the same device throughout. Allow either a direct child or one intervening shell. The child and optional write have separate ten-minute windows.
2. Run [preflight.kql](preflight.kql). Run the source check in Defender XDR. Confirm that process keys and command lines are available for the relevant development or build machines. Check manifest event coverage separately, especially on temporary runners. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Developer setup scripts, build images and legitimate lifecycle hooks installing command-line tools. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Compare resolved versions and publish times with signed build records. Require a fixed release for exemptions. Do not suppress node.exe or developer devices wholesale. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
