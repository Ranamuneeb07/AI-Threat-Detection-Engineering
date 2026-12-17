# D11 · Sustained Azure OpenAI request increase

Find sustained request growth on an individual resource without inferring the caller.

**Microsoft Sentinel Logs** · P3 · Low review · AI service owner

## Data sources

[AzureMetrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azuremetrics). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Compare two complete UTC quarter-hours with matching weekday or weekend slots over 28 days. Skip the latest 15 minutes for delivery. Require 10 weekday or four weekend history samples, a positive median, at least 100 requests and strictly more than three times that median in both slots.

[Native query](query.kql) · Lookback / cadence **29d / 15m** · ATT&CK [T1496.004](https://attack.mitre.org/techniques/T1496/004/).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Use a 29-day range and a single PT1M total series per resource. Identical timestamp and total pairs collapse. Conflicts, nulls and missing minutes invalidate a slot. Compare exports with Azure Monitor before trusting counts.

## Investigation and limitations

Inspect Duplicates, both medians, MinDays and the release calendar. Reconcile gateway identity, retries and batch jobs before asking the owner to limit capacity.

Weekday and weekend classes do not model holidays or local time shifts. Sparse services can be invisible. Totals cannot identify prompts, keys or actors. The history exceeds the scheduled-rule limit.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 3 expected findings before alert filters.

E loses a minute. F collapses a duplicate and reports one extra sample. The variants inject a conflicting total and unusually high weekend demand.
