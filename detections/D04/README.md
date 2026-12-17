# D04 · Updater write and possible logon execution

**P1 · Defender XDR Advanced Hunting · Medium review severity · Endpoint and Release Engineering**

Identify an uncommon startup write and follow it through a later user sign-in. The script can run under a different parent from the updater.

## Evidence and scope

[Microsoft · SerDia](https://www.microsoft.com/en-us/security/blog/2026/12/14/agentic-offensive-framework-used-software-supply-chain-attack-affecting-hundreds/). Updater delivery can precede execution. T1547.001 applies to Startup folder activity. Review script path variants separately. Supply-chain compromise is a possible origin.

ATT&CK context — [T1547.001](https://attack.mitre.org/techniques/T1547/001/), [T1195.002](https://attack.mitre.org/techniques/T1195/002/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Defender for Endpoint (MDE) in Defender XDR. Require [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table), [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table) and [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) on onboarded Windows devices.
2. Run [preflight.kql](preflight.kql) in Defender XDR Advanced Hunting. Confirm the updater inventory and write actions. Inspect sign-in values and command-line capture separately. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Add real updater filenames to writers. The example covers the [SerDia updater](https://www.microsoft.com/en-us/security/blog/2026/12/14/agentic-offensive-framework-used-software-supply-chain-attack-affecting-hundreds/). For verified shortcuts, populate links with DeviceId, lowercase full shortcut path and lowercase target script path.
4. Hunt hourly. Select 16 days. Compare 25 hours of writes with the preceding 14 days. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table), [DeviceLogonEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table), [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table).

## Match and triage

**Trigger.** At most 2 prior devices per writer and filename. Raise a write lead, then elevate a path match within 10 min of logon and 24 hours of the write.

**Correlation and duplicate handling.** Group by DeviceId, WriteReport (returned as ReportId), write time and PathKey. Update the same case when RunTime appears.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Legitimate sign-in scripts, endpoint management agents and a newly staged release.

**Tuning.** Check updater path, signature and release ID before exempting a file. Increase 24 hours only with corresponding scan and history changes.

**Limitations.** Only the listed Windows paths and interpreters qualify. Relative paths, other languages and boot-only execution can be missed.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Compare the updater hash and release ticket. Retrieve the exact host timeline and inspect shortcut resolution.
2. Inventory every affected host. File delivery, execution and credential exposure are separate decisions. Request containment only on corroborated compromise.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Endpoint and Release Engineering. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 6 raw findings. Native execution and alert delivery are unverified.
