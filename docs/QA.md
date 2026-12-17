# Validation record · 18 December 2026

| Check | Result | What was measured |
|---|---|---|
| Original snapshot 950cc5f | 96 comparisons, 42 findings | Python reference outputs only |
| Updated fixtures | 96 comparisons, 47 findings | Exact row counts and selected values against reviewed expectations |
| Adversarial pass | 12 reordered suites, 20 targeted edits | Repeat of A–H with separate overrides. No increase in the primary scenario count |
| Query binding | 53 package queries plus the D02 walkthrough | 12 native queries, 12 source probes, 12 base replays, 12 altered replays and five scheduled variants. The extra query checks the [investigation example](investigation.md) in its replay context. |
| YAML | Passed | Five template files and the Actions workflow parsed with Ruby Psych. No Azure deployment |
| Lab runner | Response contract checks only | Mock Graph and Log Analytics responses, malformed data and bad workspace checks |
| Live services | Not run | No Microsoft tenant queried. Ingestion, telemetry coverage, service support, precision, cost and incident delivery remain unmeasured |

[Earlier 53-query run](https://github.com/Ranamuneeb07/AI-Threat-Detection-Engineering/actions/runs/50162297678) · [Current runs](https://github.com/Ranamuneeb07/AI-Threat-Detection-Engineering/actions) · [Raw offline comparisons](offline-results.csv) · [Change log](../CHANGELOG.md)

## Release checks

The [current workflow](../.github/workflows/checks.yml) requires 54 successful static analyses including the walkthrough. The December research report records the earlier 53-query package review. Neither figure counts executed queries. Match the workflow run to the commit you are reviewing.

For a full clone with Git history, run `python -B tools/history.py`. It checks reachable Git objects for selected credentials, personal paths, contact addresses and Word metadata. GitHub Actions uses full checkout for this step. A source ZIP or shallow clone supports the quick start but cannot establish historical coverage. Review Actions logs and artifacts separately before a visibility change.

## What changed during review

The original checks accepted a local schema missing AuditLogs.Category. Microsoft Kusto.Language flagged it in the first binding run. The snapshot now includes the documented column. Both D12 custom string slots are documented CEF fields. Their label values are a local mapping requirement, with no assumed vendor default.

The Python models cover the supplied inputs. They do not emulate Kusto generally. They provide a second way to calculate expected values and can disagree with service behavior. The replay score checks selected output fields rather than every possible column. Review raw evidence and verify scheduled filters separately.

The inventory and limited secret-pattern checks cover repository files and Word XML. They are not a guarantee against sensitive content. Review local configuration and staged changes before any wider release. No cloud secrets are needed by the hosted workflow.
