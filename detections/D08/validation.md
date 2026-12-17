# D08 · Purple Team validation

**Simulated validation only.** Confirm that a discovery burst precedes access to two distinct, previously unseen destinations. The script includes the D07 logic and does not depend on a prior alert.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. It uses 23 process events, eight address snapshots and 17 destination logons. The qualifying bursts end at 11:00. The records do not create any network session.
2. Run the file. Compare A with B. In B the second logon is at 11:20 and its address snapshot is exactly two hours old. C moves that logon one minute later.
3. Inspect D and E. Two logons to one device count once. A known IP, SID and target combination at the 10:30 cutoff removes that target from E.
4. Compare F, G and H to isolate account mismatches, a stale snapshot and a missing discovery category. Inspect both source and target identities in ptHits.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Verify the source, target count and time limits

The score uses Source as its case key. Expected values show the latest target logon time, number of distinct targets and DeviceId of the last target.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | Two new targets at +5 and +12 min. | 1 | 11:12 2 A2 |
| B | Final target at +20 min. Snapshot at 09:20. | 1 | 11:20 2 B2 |
| C | Second target at minute 21. | 0 | NONE |
| D | Two logons to the same device. | 0 | NONE |
| E | Target 2 was already reached from this IP and SID at 10:30. | 0 | NONE |
| F | The second target uses another SID. | 0 | NONE |
| G | The address snapshot is 121 minutes old at the final logon. | 0 | NONE |
| H | Only two discovery categories precede the logons. | 0 | NONE |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 2 total raw findings. A should retain Source A, BurstAt 11:00 and both A1 and A2 in TargetIDs. DeviceId A2 and ReportId 811 describe the second logon. B must retain B2 and report 821.

**Fail.** Fail if a repeat counts as a new target, a stale address is accepted, source and destination are reversed or a row appears without a qualifying burst. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Inspect bursts, leases and logons separately. An inventory snapshot cannot prove exclusive address ownership. Check shared jump hosts, overlapping networks and VPN leases.

## Native telemetry and handoff

1. Switch to Defender XDR Advanced Hunting. Use [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) on the source, [DeviceNetworkInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkinfo-table) for its address snapshot and [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table) on the targets. Check the same domain SID, source address, logon type, target device ID and time. Select 15 days for the native hunt. Require two new targets within 20 minutes of the burst. The address snapshot must precede each logon by no more than two hours.
2. Run [preflight.kql](preflight.kql). Run in Defender XDR. Check the IPAddresses JSON layout. The Adapters output is a count of distinct reporting devices. Compare an approved device with its address assignment history and one destination record. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Patch jobs, jump hosts, help-desk work, reused addresses and shared administrative infrastructure. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Verify address ownership against lease or VPN records. Treat shared-source matches as lower confidence. Tune reviewed maintenance windows by source and account. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
