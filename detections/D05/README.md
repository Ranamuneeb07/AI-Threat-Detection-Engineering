# D05 · Credential alert with new outbound contact

**P1 · Defender XDR Advanced Hunting · High review severity · Endpoint response**

Prioritize a credential-access alert when the associated process or its direct child contacts a new public destination. Start the clock at process creation, even if the alert arrives later.

## Evidence and scope

[Microsoft · SerDia](https://www.microsoft.com/en-us/security/blog/2026/12/14/agentic-offensive-framework-used-software-supply-chain-attack-affecting-hundreds/). Credential collection motivated a transfer check. T1041 is a follow-up hypothesis only if investigators establish a C2 channel and transfer. This query detects neither directly.

ATT&CK context — [T1041](https://attack.mitre.org/techniques/T1041/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Defender XDR [AlertInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertinfo-table) and [AlertEvidence](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertevidence-table), plus MDE [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) and [DeviceNetworkEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkevents-table). Windows process start keys and process evidence are essential.
2. Run [preflight.kql](preflight.kql) in Defender XDR Advanced Hunting. Compare Usable with Items for process evidence. With no usable rows, investigate the original alert manually. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Inspect actual category and entity labels. Require an exact command line, matching SHA1 when present and one process key per device, alert and command in the two hours before the alert.
4. Hunt hourly. Select 16 days. Review alerts in the last 24 hours and 14 days of prior network history. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [AlertInfo](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertinfo-table), [AlertEvidence](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertevidence-table), [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceNetworkEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkevents-table).

## Match and triage

**Trigger.** One successful public connection within 15 min of process start to an unseen destination. High-priority review because two evidence sources agree.

**Correlation and duplicate handling.** Group on AlertId, DeviceId, RootKey and Dest. Timestamp and ReportId refer to the network event. NetKey identifies the process that connected.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Security tools, endpoint response utilities, newly deployed software and rotating service endpoints.

**Tuning.** Validate category and hash coverage first. Tune known tool plus destination combinations. Review ambiguous processes separately instead of joining solely on device.

**Limitations.** Long-running processes and delayed alerts can be missed. A process start is a timing proxy for the credential activity.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Use the network ReportId, device and timestamp to find the egress event. Verify the root process against the alert and proxy logs.
2. Review the original XDR alert, exact process lineage and gateway records. Do not infer credential export from a connection.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Endpoint response. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 3 raw findings. Native execution and alert delivery are unverified.
