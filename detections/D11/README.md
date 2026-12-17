# D11 · Azure OpenAI request surge

**P3 · Microsoft Sentinel Logs · Low review severity · AI service owner**

Find sustained changes in resource-level request counts, using matched UTC quarter-hours from prior days. This is a cost and access investigation lead.

## Evidence and scope

[Google and Mandiant · agentic abuse](https://cloud.google.com/blog/topics/threat-intelligence/from-prompting-to-autonomy-the-evolution-of-adversarial-ai). Google reported abuse of AI capacity. This test considers possible service hijacking. A volume increase alone is weak evidence.

ATT&CK context — [T1496.004](https://attack.mitre.org/techniques/T1496/004/). These are investigation hypotheses. The query does not attribute AI use.

## Run in the native product

1. Read the [telemetry requirements](../../docs/telemetry.md) and confirm access. Azure Monitor diagnostic export of [AzureOpenAIRequests](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics) to [AzureMetrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azuremetrics). Confirm the resource supports export and the chosen metric is populated. Use gateway logs for identity.
2. Run [preflight.kql](preflight.kql) in Microsoft Sentinel Logs. Check TimeGrain, populated Total and ingestion delay. Sparse rows require a deliberate missing-data policy. Verify all additional inputs against their schema and one authorized example.
3. Configure a working copy of [query.kql](query.kql). Set floorRequests per resource class. Require a single one-minute series. Duplicate exports or omitted zero minutes invalidate the completeness test. Check [flattened dimensions](https://learn.microsoft.com/en-us/azure/azure-monitor/platform/diagnostic-settings).
4. Run in Sentinel Logs every 15 min for hunting. Select 29 days. Allow 15 min for metric delivery. Set the portal range to cover the whole scan. Look for partial results or truncation before triaging.

Tables — [AzureMetrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azuremetrics).

## Match and triage

**Trigger.** Two complete consecutive 15-minute bins must each exceed 3 times their median and reach 100 requests by default. Require 14 valid prior days per slot and positive medians.

**Correlation and duplicate handling.** Group by Rid and Start. TimeGenerated is the end of the second bin. MinDays is the smaller history sample.

**Alert policy.** Run as a manual hunt. No scheduled analytic ships for this package.

**Expected legitimate cases.** Product launches, retries, scheduled batch workloads, tests and traffic moved between resources.

**Tuning.** Compare normal peak traffic and weekday effects. Set a service-owner floor. Build a separate cold-start review for sparse or new deployments.

**Limitations.** This needs more than the 14-day scheduled-rule window. For automation, persist validated baselines first. Counts do not show who sent a request or what it contained.

## Investigation and response

1. Save the UTC interval, query version, source event IDs and link to restricted evidence. Compare slot completeness and owner forecasts. Reconcile gateway requests to resource identity and model deployment.
2. Confirm requests against API gateway and release logs before attributing cost or limiting capacity.
3. Record confirmed impact, confidence, alternative explanation and disposition. Escalate to AI service owner. Follow the [approval and rollback procedure](../../docs/implementation.md) before changing access or devices.

## Reproduce

Use the [step-by-step validation plan](validation.md) and [self-contained simulation](replay.kql). Expect eight verdicts and 2 raw findings. Native execution and alert delivery are unverified.
