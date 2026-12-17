# D07 · Rapid discovery under one parent

**P2 · Defender XDR Advanced Hunting · Medium review severity · Endpoint operations**

Look for a single Windows parent process driving several kinds of discovery. At least one category must be uncommon for that device, account and parent filename.

## Evidence and scope

[Anthropic · espionage campaign](https://www.anthropic.com/news/disrupting-AI-espionage). The reported automation motivates a Windows discovery proxy. Each utility maps to a possible discovery category. No particular utility is attributed to the campaign.

ATT&CK context — [T1033](https://attack.mitre.org/techniques/T1033/), [T1087](https://attack.mitre.org/techniques/T1087/), [T1069](https://attack.mitre.org/techniques/T1069/), [T1082](https://attack.mitre.org/techniques/T1082/), [T1016](https://attack.mitre.org/techniques/T1016/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. MDE to Defender XDR, [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) with AccountSid, command lines and InitiatingProcessUniqueId. Obtain asset roles and assessment schedules.
2. Run [preflight.kql](preflight.kql) in Defender XDR Advanced Hunting. Verify that process keys are populated. Compare device role coverage before enabling the rarity test. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Check local utility names and action labels. Historical rarity uses parent filename. The live grouping uses the parent process key.
4. Hunt hourly. Select 15 days for 90 min of current activity plus 14 prior days. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table).

## Match and triage

**Trigger.** At least 3 of 4 categories within a rolling 5 min. One category must occur on fewer than 3 previous days. Medium. Diversity reduces repeated-command noise.

**Correlation and duplicate handling.** Group by DeviceId, AccountSid and Tree. Anchor starts the window. Timestamp marks the last event in the earliest qualifying window for that tree.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Inventory scans, troubleshooting bundles and authorized security assessments.

**Tuning.** Compare like device roles. For new devices require stronger corroboration or D08. Add a scoped exception by approved parent, asset group and expiry.

**Limitations.** This classifier recognizes listed utilities only. It does not cover all scripts or APIs. Busy long-lived parents can make the event-to-event join expensive.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Review the recorded categories, parent image, source SID and asset function, then seek later logons.
2. Identify the initiating user and support ticket, then pivot to destination-side logons in D08.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Endpoint operations. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 4 raw findings. Native execution and alert delivery are unverified.
