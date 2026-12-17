# D08 · New remote logons after discovery

**P2 · Defender XDR Advanced Hunting · High review severity · Identity and Endpoint**

Run the D07 logic independently, then look for the same domain account reaching new devices from an IP recently observed on the discovery host.

## Evidence and scope

[Anthropic · espionage campaign](https://www.anthropic.com/news/disrupting-AI-espionage). Movement after discovery motivates a target-side correlation. Domain logons may reflect legitimate administration. No specific remote protocol is inferred.

ATT&CK context — [T1021](https://attack.mitre.org/techniques/T1021/), [T1078.002](https://attack.mitre.org/techniques/T1078/002/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. MDE to Defender XDR, [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceNetworkInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkinfo-table) on the source and [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table) on each destination. Verify network snapshots and domain SID consistency.
2. Run [preflight.kql](preflight.kql) in Defender XDR Advanced Hunting. Confirm IPEntries is nonzero and verify the join with a known managed source and destination. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Inspect the IPAddresses array and logon labels. Confirm the site has unique address assignments. Filter to one routing domain if private addresses overlap.
4. Hunt hourly. Select 15 days. A network snapshot must precede a logon by at most 2 hours. The D07 calculation is embedded in this query. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceNetworkInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkinfo-table), [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table).

## Match and triage

**Trigger.** At least 2 distinct new destination devices within 20 min after the discovery burst, for the same source IP and SID. High-priority investigation.

**Correlation and duplicate handling.** Group by Source, AccountSid, IP and Tree. DeviceId is the latest destination. TargetIDs holds the full set up to 100 devices.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Patch jobs, jump hosts, help-desk work, reused addresses and shared administrative infrastructure.

**Tuning.** Verify address ownership against lease or VPN records. Treat shared-source matches as lower confidence. Tune reviewed maintenance windows by source and account.

**Limitations.** Historical novelty is by IP, SID and destination, not a stable source ID. Stale snapshots or brokered connections can misattribute activity.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Confirm leases and NAT at the event time. Verify target events, account privilege and session type.
2. Check logon type, target-side operations and source ownership before expanding incident scope.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Identity and Endpoint. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 2 raw findings. Native execution and alert delivery are unverified.
