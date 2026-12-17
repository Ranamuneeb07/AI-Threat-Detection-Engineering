# D12 · Validation

G has conflicting machines. H has no gateway ID. Both fail. The variants change tenant, remove one file’s ID and restore H’s missing mapping.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 2 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D12. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Three files at 11:00, 11:04 and 11:09. Allowed upload at 11:20. | 1 | 11:20 3 device-a |
| B | Last file at 11:15. Upload exactly 30 minutes later. | 1 | 11:45 3 device-b |
| C | Upload 31 minutes after the third file. | 0 | NONE |
| D | Three downloads span 16 minutes. | 0 | NONE |
| E | Three events represent only two file IDs. | 0 | NONE |
| F | The gateway records a blocked action. | 0 | NONE |
| G | Both device identifiers exist but conflict. | 0 | NONE |
| H | Absent gateway machine ID. A UPN alone must not link a file. | 0 | NONE |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| A | Same UPN and machine in another organization | NONE |
| B | Only two downloads have matching machine evidence | NONE |
| H | Gateway machine mapping arrives on a later snapshot | 11:20 3 device-h |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Verify the completion semantics with the gateway owner. Check individual object IDs against DLP fingerprints or a destination receipt. Handle UPN-only activity separately from this hunt.

Manual hunt. No scheduled rule or automated containment. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
