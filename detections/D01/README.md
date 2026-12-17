# D01 · Device-code authorization outside inventory

**P1 · Microsoft Sentinel Logs · Medium review severity · Identity**

Find a successful authorization outside the approved account and app inventory. A genuine sign-in can grant access the employee did not intend.

## Evidence and scope

[Microsoft · EvilTokens](https://www.microsoft.com/en-us/security/blog/2026/09/22/unmasking-eviltokens-getting-to-the-root-of-device-code-phishing/). Device authorization can grant an unintended session. A success is only a lead for possible token acquisition.

ATT&CK context — [T1528](https://attack.mitre.org/techniques/T1528/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. [Entra ID connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-azure-active-directory) with [SigninLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/signinlogs) and [AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs). Enable both categories. Entra ID P1 or P2 is required for Sentinel sign-in ingestion.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Expect both feeds. Zero codes can be normal. Compare with the Entra portal before concluding the protocol is unused. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Populate approved with lowercase tenant ID|user object ID|app ID strings. Empty means review every successful pair. Validate the three IDs before granting any exception.
4. Sentinel every 15 min. Query 30 min. Group by fixed 15-minute UTC slices. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [SigninLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/signinlogs), [AADNonInteractiveUserSignInLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs).

## Match and triage

**Trigger.** One successful deviceCode event. Authorization alone warrants verification. Start at medium severity.

**Correlation and duplicate handling.** Group by Pair and Slice. Map UserId as the Entra account ID with AADTenantId. Keep IPs and Records as supporting evidence.

**Alert policy.** [Sentinel preview template](rule.yaml) · Medium · 15m / 30m (frequency / history). Trigger if more than zero rows remain. Use the native match. Verify approved triples before pilot.

**Expected legitimate cases.** Meeting-room accounts, device enrollment and approved command-line clients.

**Tuning.** Scope exceptions to exact triples with an owner and expiry. Review the same user across adjacent slices. Missing tenant or object IDs are excluded.

**Limitations.** Does not detect later token use when the original protocol is absent. A new session is not proof of theft.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Confirm the exact tenant, application publisher, client and sign-in ID. Check consent and subsequent resource use independently.
2. Confirm the user’s intent out of band. If denied, preserve the sign-in ID, review D02 and D03, then follow the approved session-response process.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to Identity. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 4 raw findings. Native execution and alert delivery are unverified.
