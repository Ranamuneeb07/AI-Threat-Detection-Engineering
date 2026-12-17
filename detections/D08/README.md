# D08 · New remote logons following discovery

Identify new target systems after a D07 window without assuming stable IP ownership.

**Defender XDR Advanced Hunting** · P2 · Medium review · Identity and Endpoint

## Data sources

[DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceNetworkInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkinfo-table), [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Match each logon to observations from the preceding two hours, across all observed owners. Reject competing owners. Build historical novelty by resolved source device, SID and target. For each qualifying discovery window require two new targets for the same SID and address within 20 minutes.

[Native query](query.kql) · Lookback / cadence **15d / 1h** · ATT&CK [T1021](https://attack.mitre.org/techniques/T1021/), [T1078.002](https://attack.mitre.org/techniques/T1078/002/).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Select 15 days. Scope to one routing domain. Populate shared with normalized parse_ipv6 values for known brokers, VPN and NAT addresses. Source and destination telemetry are both required.

## Investigation and limitations

Confirm address ownership against DHCP or VPN history and check target-side actions. Compare jump hosts, support sessions and patch activity.

A single observed device can still sit behind NAT. Missing older observations can make a target look new. Lower confidence when network coverage is sparse. Review overlapping bursts once per source and tree.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 2 expected findings before alert filters.

E uses a separate historical snapshot. G fails at 121 minutes. The variant places two owners on the same IP and must remove A.
