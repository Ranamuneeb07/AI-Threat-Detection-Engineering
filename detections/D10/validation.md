# D10 · Validation

E now qualifies as returning with five unfamiliar names. D counts versions once. The variants test a retry and a missing fifth read.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 4 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D10. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Five distinct names over eight minutes. | 1 | 11:20 11:28 5 new 5 |
| B | Five names within exactly ten minutes. | 1 | 11:20 11:30 5 new 5 |
| C | Fifth name arrives at minute 11. | 0 | NONE |
| D | Five different versions of one secret. | 0 | NONE |
| E | A returning reader accesses five names absent from its earlier vault history. | 1 | 11:20 11:28 5 returning 5 |
| F | The fifth request returns HTTP 403. | 0 | NONE |
| G | Five reads have no usable caller ID. | 0 | NONE |
| H | Same caller has a prior read on a different vault. | 1 | 11:20 11:28 5 new 5 |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | One of the five reads is retried | 11:20 11:28 5 new 5 |
| B | Late fifth read is absent at first evaluation | NONE |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Check Returning, UnseenNames, Anchor and IPs against a rollout or rotation. Resolve the caller to a person or workload. Keep secret paths and values out of tickets.

[Scheduled preview](rule.yaml) · High. Five names for a new caller or five with three unseen for a returning caller. Four eligible fixture rows. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
