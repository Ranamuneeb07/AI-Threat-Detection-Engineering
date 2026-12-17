# Running and evaluating a detection

See the [configuration matrix](configuration.md) before using a native query and the [D02 example](investigation.md) for an end-to-end synthetic investigation.

## Local checks

Use Python 3.10+ from the repository root. The offline models, generators and comparison tools use the standard library. No Microsoft credentials are used in CI.

```sh
python -B tools/check.py
python -B tools/lab.py all --variant
ruby tools/yaml_check.rb
dotnet run --project tools/kusto/Check.csproj
```

The first command checks the packaged inputs, projections, committed replays and expected results. The second builds 12 additional replay queries under ignored local/variants. The last two commands mirror the hosted YAML and semantic checks. Use Ruby 3 with Psych and .NET 8 SDK. The first build restores [Microsoft.Azure.Kusto.Language 12.4.1](https://www.nuget.org/packages/Microsoft.Azure.Kusto.Language/12.4.1) from NuGet. It supplies the official parser. [ParseAndAnalyze](https://learn.microsoft.com/en-us/kusto/api/netfx/kusto-language-parse-queries?view=microsoft-fabric) checks names and types against the local schema snapshot. It cannot check service limits, real data shapes or authorization.

To revise inputs, update fixtures.json and test.json. Review expected.json independently. Run `python -B tools/replay.py` and inspect the diff. The expected file never comes from the query result. Update docs/offline-results.csv only after reviewing the observed difference. See [contribution notes](../CONTRIBUTING.md).

## Synthetic run

1. Copy an entire replay.kql into an authorized Azure Monitor Logs or Sentinel Logs editor. For D04–D08 also check Defender Advanced Hunting compatibility. No live table is needed. Do not run the text inside a fixture as a command.
2. Require all eight cases exactly once. Compare expected and observed fields, then replace everything from `// SCORING BLOCK` onward with `ptHits`. Verify raw identity, time, negative controls and counts in the selected package.
3. For the second pass, use the locally generated variant. It reverses input order and changes specific rows per [challenges.json](challenges.json). For D02 and D10 compare the missing-event snapshot first, then the complete base input. This models delayed availability without asserting a live ingestion SLA.
4. Export only the synthetic scores, if needed. Check an unmodified UTF-8 CSV with `python -B tools/compare.py D02 /path/to/scores.csv`. Add `--variant` for a changed replay. Keep all exports in restricted storage outside Git.

## Optional API runner

Only use an approved lab account and review the generated query before submission. The runner defaults to writing a file. It submits one synthetic query only with `--execute`. No native query, deployment or remediation is submitted. Use an existing Azure CLI session for the intended tenant. Verify the active account with `az account show`. Use query access to the specified lab workspace or Microsoft Graph delegated ThreatHunting.Read.All plus product permissions. If that client has no authorized scope, use the portal route. No extra permission is granted by this tool.

```sh
python -B tools/lab.py D02 --execute --workspace "$LAB_WORKSPACE_ID"
python -B tools/lab.py D06 --execute --surface defender --variant
```

Use a workspace GUID, not a subscription or directory ID. In PowerShell the environment variable syntax is `$env:LAB_WORKSPACE_ID`. Public cloud endpoints only. See [Log Analytics authentication](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api) and [Graph runHuntingQuery](https://learn.microsoft.com/en-us/graph/api/security-security-runhuntingquery?view=graph-rest-1.0). An access error or unsupported operator means blocked or failed. Never count it as a pass.

## Native evidence and handoff

Run preflight.kql under read-only access, then verify every additional table with one approved example. Compare source event time and arrival, populated identifiers and retention. Missing prerequisites are blocked. Use a private copy of [the scorecard](scorecard.csv).

For a historical review set stopAt to a fixed UTC datetime and widen the portal selector to include the entire lookback. Compare known incidents, approved activity and busy periods. Review both matched and missed examples. Report sample size, benign matches per reviewed finding, median event-to-triage delay and duplicate incidents. Agree on the review budget before tuning.

Use the [Sentinel content authoring guide](https://learn.microsoft.com/en-us/azure/sentinel/sentinel-analytic-rules-creation). Copy the YAML query including its final filter into a **disabled** lab rule with the supplied threshold, period and frequency. YAML is source format. The [portal import](https://learn.microsoft.com/en-us/azure/sentinel/import-export-analytics-rules) expects ARM JSON. InPreview is a maturity label. It does not turn off a rule.

Detach outbound actions. In an isolated pilot check two overlapping runs using approved telemetry. Verify account or resource mapping, evidence IDs and routing, and reconcile repeated results before counting incidents. A synthetic replay creates no native alert. For manual hunts ask a second analyst to reproduce a sample. Fail unintended response, missing evidence or wrong attribution. Restore the last reviewed version after a failed pilot.

Automate read-only enrichment. Validate exposure and require approval for access, mail or device changes. Keep deployment settings, business exceptions and incident records outside this project.
