# D11 · Purple Team validation

**Simulated validation only.** Check for high request volume in two consecutive complete quarter-hours. This P3 hunt tests resource usage only. It does not identify the caller, content or intent.

## Lab setup

Use an authorized Azure Monitor Logs or Sentinel Logs editor. The [replay](replay.kql) uses local datatables and a fixed clock of 10 December 2026 at 12:00 UTC. No connector or tenant data is required for this step. Treat every command-like string as inert text. Never schedule a replay.

## Exercise

1. Open `replay.kql`. Eight resource profiles expand into 3,570 synthetic minute records. No Azure resource, model request or billing action is created.
2. Run the complete file. At the 12:00 test clock the current slots start at 11:15 and 11:30 and end at 11:45. The newest quarter-hour is deliberately excluded.
3. Check A through D. Each current sum must be at least 100 and strictly greater than three times the median. B reaches the floor exactly. C reaches only the ratio boundary.
4. Review E through H. Missing or duplicate minutes, fewer than 14 historical slots and a zero median should produce no candidate. Inspect MinDays in ptHits.

Run the entire file once for scores. In a second copy, replace everything from `// SCORING BLOCK` to the end with `ptHits`, retaining its preceding semicolon. The [input dataset](fixtures.json), [test configuration](test.json) and [expected results](expected.json) are provided separately for review.

## Require two complete, elevated intervals

The uppercase resource ID identifies the case. Values show FirstRequests, LastRequests and MinDays. The normal median is 30 per interval unless a test states otherwise.

| Case | Synthetic conditions | Rows | Comparison value |
|---|---|---:|---|
| A | 120 requests in each current interval. | 1 | 120 120 14 |
| B | 100 in each interval, exactly at the floor. | 1 | 100 100 14 |
| C | Median 45. First interval 135, second 150. | 0 | NONE |
| D | First interval 99, second 120. | 0 | NONE |
| E | One minute is missing from the second interval. | 0 | NONE |
| F | One minute is duplicated in the second interval. | 0 | NONE |
| G | Only 13 complete historical days per slot. | 0 | NONE |
| H | Both historical medians are zero. | 0 | NONE |

**Pass.** Exactly eight unique PASS rows A–H, no extra cases and 2 total raw findings. A and B must start at 11:15 and report TimeGenerated 11:45. Check that FirstMedian and LastMedian are both 30 and the minimum sample size is 14. A separate copy ending in ptAzureMetrics followed by | count should return 3,570.

**Fail.** Fail if a single high slot qualifies, equality to three times the median passes, an incomplete interval counts or the latest unprocessed period enters the calculation. A parse failure, missing verdict, unexpected finding or wrong field also fails this stage.

**Correction.** Inspect totals and base. Compare row count with distinct minutes and confirm the UTC alignment. Treat a missing or zero baseline as a separate coverage question for the resource owner.

## Native telemetry and handoff

1. Switch to Microsoft Sentinel Logs. Export [AzureOpenAIRequests](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics) at one-minute granularity to [AzureMetrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azuremetrics). Confirm TimeGrain, Total and resource ID. [Diagnostic export](https://learn.microsoft.com/en-us/azure/azure-monitor/platform/diagnostic-settings) can flatten dimensions. A gateway or application log is needed for caller attribution. For live hunting select 29 days. Compare the same UTC slots over 28 days. Each slot needs at least 14 valid historical days, a positive median and 15 unique minute rows. Allow 15 minutes for delivery.
2. Run [preflight.kql](preflight.kql). Run in Sentinel Logs. Verify the PT1M or equivalent grain and compare one resource with Azure Monitor. The [14-day scheduled-rule limit](https://learn.microsoft.com/en-us/azure/sentinel/scheduled-rules-overview) cannot accommodate this full baseline. Keep the query in hunting unless a separate baseline is available. Compare the source with destination fields and event time. An empty sample or insufficient access blocks this test.
3. Run the native query on approved history. For a prior UTC slice, set the portal range to include all required history and set stopAt to the chosen UTC end. Include this normal control group — Product launches, retries, scheduled batch workloads, tests and traffic moved between resources. Classify matches and document the reviewed denominator.
4. A second analyst must reproduce one approved example and explain the evidence. No alert is created by a manual query.
5. Compare normal peak traffic and weekday effects. Set a service-owner floor. Build a separate cold-start review for sparse or new deployments. Repeat every case after changes. Use the [scorecard](../../docs/scorecard.csv) privately. Fail wrong ownership, missing expected evidence or unintended actions. Keep unresolved checks blocked. Delete working copies per lab policy.
