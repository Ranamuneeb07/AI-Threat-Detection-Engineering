# D01 · Validation

Inspect H for Incomplete identity and F for an included lower boundary. The variant moves F to the excluded upper edge.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 6 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D01. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Two IDs across both feeds. One ID repeats at 11:48. | 1 | 11:45 app-a 2 Outside inventory |
| B | Exact tenant, user and app exception. | 0 | NONE |
| C | Failed authorization at 11:50. | 0 | NONE |
| D | User D has approval for app-a only. Event uses app-b. | 1 | 11:45 app-b 1 Outside inventory |
| E | Successes at 11:44 and 11:45. | 2 | 11:30 app-a 1 Outside inventory / 11:45 app-a 1 Outside inventory |
| F | Success at exactly 11:30. | 1 | 11:30 app-a 1 Outside inventory |
| G | Successful OAuth flow without device code. | 0 | NONE |
| H | Device-code success with no app ID. | 1 | 11:45 missing 1 Incomplete identity |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| F | Upper boundary belongs to the next run | NONE |
| B | A user and app approved in another tenant | 11:45 app-a 1 Outside inventory |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Check session intent by a known channel and trace the original sign-in ID into mailbox activity. Meeting-room devices and authorized command-line clients are common exceptions.

[Scheduled preview](rule.yaml) · Medium. Outside inventory only. Five eligible fixture rows after inventory configuration. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
