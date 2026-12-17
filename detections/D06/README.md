# D06 · Unexpected nested global npm installation

**P2 · Defender XDR Advanced Hunting · Medium review severity · Release Engineering**

Detect a nested global npm install under a package installation, as in the [Cline release incident](https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm). This query identifies an endpoint candidate. Only registry and build records establish release authorization.

## Evidence and scope

[Cline · publication incident](https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm). The unapproved package caused an additional installation. A nested installer is an effect. Release provenance must be checked independently.

ATT&CK context — [T1195.001](https://attack.mitre.org/techniques/T1195/001/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. MDE to Defender XDR with [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table) and [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table). Obtain registry versions and release-job history from Engineering. Hosted runners need their own retained logs.
2. Run [preflight.kql](preflight.kql) in Defender XDR Advanced Hunting. Verify the actual node filenames, parent names and key coverage, especially on short-lived runners. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Populate approved with exact lowercase package@version|tool@version pairs only after verifying a release. Leave unknown, moving tags and unversioned installs under review.
4. Hunt hourly with a 2-hour range. Require a direct child or one shell between installers. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table).

## Match and triage

**Trigger.** One global child install within 10 min of a parent install. Medium. A package.json write by the child within 10 min adds support.

**Correlation and duplicate handling.** DeviceId, Root and ToolKey identify the pair. Timestamp and ReportId come from the child. FirstWrite may be empty.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Developer setup scripts, build images and legitimate lifecycle hooks installing command-line tools.

**Tuning.** Compare resolved versions and publish times with signed build records. Require a fixed release for exemptions. Do not suppress node.exe or developer devices wholesale.

**Limitations.** Only a subset of npm command forms is parsed. Other managers, longer ancestry and missing keys need separate review. FirstWrite alone cannot identify the package contents.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Compare package versions, registry publication and CI run identity. Confirm the child install on affected endpoints.
2. Review the lockfile and registry release against the build ledger. Inspect an unexpected install before escalating to release containment.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Release Engineering. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 4 raw findings. Native execution and alert delivery are unverified.
