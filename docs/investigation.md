# D02 investigation · Two sign-ins, one mailbox event

An analyst sees a mailbox read from a new network. Which sign-in deserves investigation? The most recent one is a weaker match in this case.

This exercise uses [synthetic input A](../detections/D02/fixtures.json). Times are UTC. The results below are reviewed expectations and [offline model output](offline-results.csv). No tenant data was used.

## Reconstruct the sequence

| Time in December 2026 | Record | Evidence |
|---|---|---|
| 7–9 Dec, 12:00 each day | A3, A2, A1 | User A in tenant `lab` signs in on three distinct days through ASN 64501. |
| 10 Dec, 11:00 | A4 | Successful sign-in through ASN 64502 on `192.0.2.99` with application `client`. The fixture repeats A4. |
| 10 Dec, 11:03 | A6 | Same user, application and new ASN, but the address is `192.0.2.10`. Other users, including B, also appear on this exit. |
| 10 Dec, 11:10 | A5 | Exchange records `MailItemsAccessed` by `a@lab.invalid`. Client IP is `192.0.2.99:443` and client application is `client`. |

[The hunt](../detections/D02/query.kql) pairs records by organization and normalized actor within 30 minutes. It strips the port before comparing IPs. A duplicate A4 produces no extra pair. A query that kept only the latest sign-in would discard the strongest match.

| Mail / sign-in | Delay | IP agrees | App agrees | Shared exit observed | Preview decision |
|---|---:|---|---|---|---|
| A5 / A4 | 10 min | Yes | Yes | No | Retain. Both event IDs are present. |
| A5 / A6 | 7 min | No | Yes | Yes | Keep for investigation only. |

## Reproduce the decision

1. From the repository root run `python -B tools/check.py`. Find D02,A in the offline CSV. Expect two rows represented by `A5 A4 BOTH single 11:10 / A5 A6 APP shared 11:10`.
2. In an authorized lab, run the entire [base replay](../detections/D02/replay.kql). Expect eight score rows, one per letter. Case A should report `ActualRows = 2`. Case B adds a third raw finding across the suite.
3. In a second copy, replace the scoring block starting at `// SCORING BLOCK` with the following final expression. Leave the definition of `ptHits` intact.

```kusto
ptHits
| where OfficeId == "A5"
| extend Eligible = IPMatch and AppMatch and not(SharedIP)
    and isnotempty(SignInId) and isnotempty(OfficeId)
| project Login, TimeGenerated, OfficeId, SignInId, IPMatch, AppMatch, SharedIP, Eligible
| order by Login asc
```

4. Compare both pairs with the table above and the [preview filter](../detections/D02/rule.yaml). Fail if A4 disappears, duplicates inflate the count or A6 becomes eligible.
5. Generate the delayed-input variant with `python -B tools/lab.py D02 --variant`. In the generated `local/variants/D02-replay.kql`, A5 is missing. Expect zero A findings at that point. The base input models the later snapshot with A5 available. The variant also changes B’s history. This test cannot measure service ingestion delay.

## Analyst disposition

**Open one medium-priority review for A5.** Preserve both sign-in IDs and check whether the exit was assigned to the user at 11:00. A single observed user on an IP does not establish exclusive use.

- Verify access with the mailbox owner through a known channel. Check delegated access, client identity, device evidence and VPN leases.
- If the owner confirms the activity and the device and egress records agree, document the evidence and close as expected activity.
- If the owner denies it and independent evidence corroborates misuse, investigate adjacent consent, rule and forwarding changes. Request incident-owner approval for session revocation.
- If evidence is unavailable, record the attribution gap. The synthetic trace alone establishes neither token theft nor AI involvement.
