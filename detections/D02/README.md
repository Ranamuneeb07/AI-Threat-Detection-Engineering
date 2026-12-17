# D02 · Unfamiliar ASN followed by mailbox access

Preserve every qualifying sign-in behind an Exchange access event.

**Microsoft Sentinel Logs** · P1 · Medium review · Identity and Messaging

## Data sources

[AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs), [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Reserve two hours for mail and another 30 minutes for preceding sign-ins. Require three earlier active UTC days on one ASN and an unseen current ASN. Join by tenant and normalized actor UPN, then require mail within 30 minutes. Keep distinct pairs with a client or normalized IP match. Alert only on both, with event IDs and no observed or inventoried shared exit.

[Native query](query.kql) · Lookback / cadence **14d / 1h** · ATT&CK [T1078.004](https://attack.mitre.org/techniques/T1078/004/), [T1114.002](https://attack.mitre.org/techniques/T1114/002/).

## Deployment status

[Scheduled preview](rule.yaml) · Medium. IP and app match, usable event IDs, no shared IP. One eligible fixture row. No live validation recorded.

Populate knownSharedIPs with canonical parse_ipv6 strings. Two different user IDs on an exit in the recent interval mark it shared. Use both the Exchange workload and non-interactive sign-ins. Confirm that organization fields refer to the same tenant.

## Investigation and limitations

Group by Org and OfficeId. Review each SignInId, delegate, mailbox owner, client and VPN lease. A newer app-only pair must not erase an earlier dual match.

Low-volume NAT can look unique. Alias changes, aggregated mailbox events and incomplete IP coverage can break attribution. An ASN change cannot prove session replay.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 3 expected findings before alert filters.

A must retain A4 and A6. Only A4 qualifies for the preview. B stays in the hunt at exactly 30 minutes. Compare the variant with the normal run to model late delivery.
