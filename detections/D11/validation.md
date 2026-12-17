# D11 · Validation

E loses a minute. F collapses a duplicate and reports one extra sample. The variants inject a conflicting total and unusually high weekend demand.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 3 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D11. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | 120 requests in each current interval. | 1 | 120 120 10 0 |
| B | 100 in each interval, exactly at the floor. | 1 | 100 100 10 0 |
| C | Median 45. First interval 135, second 150. | 0 | NONE |
| D | First interval 99, second 120. | 0 | NONE |
| E | One minute is missing from the second interval. | 0 | NONE |
| F | One minute is duplicated in the second interval. | 1 | 120 120 10 1 |
| G | Only 13 complete historical days per slot. | 0 | NONE |
| H | Both historical medians are zero. | 0 | NONE |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| F | Conflicting values at one instant invalidate the slot | NONE |
| A | Weekend peaks do not affect Thursday | 120 120 10 0 |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Inspect Duplicates, both medians, MinDays and the release calendar. Reconcile gateway identity, retries and batch jobs before asking the owner to limit capacity.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
