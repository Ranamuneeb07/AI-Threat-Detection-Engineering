# D02 · Validation

A must retain A4 and A6. Only A4 qualifies for the preview. B stays in the hunt at exactly 30 minutes. Compare the variant with the normal run to model late delivery.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 3 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D02. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | A later app-only login must not hide an earlier dual match. Duplicate A4 collapses. | 2 | A5 A4 BOTH single 11:10 / A5 A6 APP shared 11:10 |
| B | Mail at +30 min. Same app. Different IP. | 1 | B5 B4 APP shared 11:30 |
| C | Mail at +31 min. Same IP. | 0 | NONE |
| D | Current ASN already appears in history. | 0 | NONE |
| E | Only two earlier active days. | 0 | NONE |
| F | Neither the app nor the IP matches. | 0 | NONE |
| G | Matching user in a different organization. | 0 | NONE |
| H | Mail occurs one minute before the sign-in. | 0 | NONE |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | Delayed mail record is absent in the first snapshot | NONE |
| B | A formerly unfamiliar ASN appears in historical telemetry | NONE |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Group by Org and OfficeId. Review each SignInId, delegate, mailbox owner, client and VPN lease. A newer app-only pair must not erase an earlier dual match.

[Scheduled preview](rule.yaml) · Medium. IP and app match, usable event IDs, no shared IP. One eligible fixture row. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
