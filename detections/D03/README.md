# D03 · External forwarding configuration

**P1 · Microsoft Sentinel Logs · Medium review severity · Messaging**

Find changes that could redirect messages. Keep unresolved directory recipients in a manual review queue so they do not become false claims of external forwarding.

## Evidence and scope

[Microsoft · EvilTokens](https://www.microsoft.com/en-us/security/blog/2026/09/22/unmasking-eviltokens-getting-to-the-root-of-device-code-phishing/). The campaign featured mailbox changes. This tests a related forwarding risk, separate from concealment or proof of delivery.

ATT&CK context — [T1114.003](https://attack.mitre.org/techniques/T1114/003/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Microsoft 365 connector, Exchange workload in [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity). Check Exchange audit policy, Parameters and success labels. Obtain accepted domains and [forwarding policy](https://learn.microsoft.com/en-us/defender-office-365/outbound-spam-policies-external-email-forwarding) from Messaging.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Confirm that the expected parameter names actually arrive. An empty result may reflect missing auditing. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Replace example.invalid with every accepted domain in lowercase. Add approved routes only after validating the actual Target value. For unresolved names, look up the Exchange recipient manually.
4. Sentinel hourly. Read 7 days, reviewing changes in the latest 2 hours. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity).

## Match and triage

**Trigger.** One unapproved route. Medium for new external changes. Informational for repeats or unresolved recipients. Never alert on Configure domains.

**Correlation and duplicate handling.** Use OfficeId and Route. Actor made the change. Target can be a rule identity instead of a mailbox. Confirm the object in Exchange.

**Alert policy.** [Sentinel preview template](rule.yaml) · High · 1h / 7d (frequency / history). Trigger if more than zero rows remain. Require Status equal to New external route. Route repeats and unresolved targets to manual review. The sentinel value example.invalid disables new-route classification.

**Expected legitimate cases.** Approved case forwarding, shared service mailboxes and reapplication of an existing rule.

**Tuning.** Allow only a verified tenant, target and recipient combination. Check both hidden rules and mailbox-level settings. Preserve repeat changes for investigation.

**Limitations.** New means absent from the comparison window. Address extraction cannot resolve groups, mixed aliases or all nonstandard formats. Other operation types need separate coverage.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Resolve the mailbox and each final recipient. Trace a delivered message using approved evidence.
2. Check the effective rule and message trace. A configured route can be blocked by policy. Preserve settings before approved removal.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Messaging. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 4 raw findings. Native execution and alert delivery are unverified.
