# D08 · Validation

E uses a separate historical snapshot. G fails at 121 minutes. The variant places two owners on the same IP and must remove A.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 2 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D08. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Two new targets at +5 and +12 min. | 1 | 11:12 2 A2 |
| B | Final target at +20 min. Snapshot at 09:20. | 1 | 11:20 2 B2 |
| C | Second target at minute 21. | 0 | NONE |
| D | Two logons to the same device. | 0 | NONE |
| E | Target 2 was already reached from this IP and SID at 10:30. | 0 | NONE |
| F | The second target uses another SID. | 0 | NONE |
| G | The address snapshot is 121 minutes old at the final logon. | 0 | NONE |
| H | Only two discovery categories precede the logons. | 0 | NONE |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | Two devices claimed the same address within the lease horizon | NONE |

## Native evidence

Run the [source check](preflight.kql) in Defender XDR Advanced Hunting and confirm [field coverage](README.md). Use an approved normal example. Confirm address ownership against DHCP or VPN history and check target-side actions. Compare jump hosts, support sessions and patch activity.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
