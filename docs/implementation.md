# Implementation and investigation

## Pilot the smallest useful scope

1. **Days 1–30.** Inventory duplicate alerts, licenses, table retention, connector delay and analyst capacity. Select a single organization and controlled cohort. Keep local mappings and incident evidence outside the repository. Assign an owner and expiry to each exception.
2. **Days 31–60.** Run all [simulations](../README.md) in a lab. Run each source probe separately with read-only access. For historical evaluation set the time picker to include the entire lookback and replace only `let stopAt = now();` in a scratch copy with a fixed UTC datetime. Compare busy and quiet windows, release days, remote workers and approved support work. Keep the sample and outcome counts.
3. **Days 61–90.** Pilot D01–D05 where ready. Test D06–D10 with the owners in the [matrix](coverage.md). Keep D11 and D12 as hunts. Reassess after any material connector, identity or release change.

## Scheduled analytics

Use the Microsoft [template authoring guidance](https://learn.microsoft.com/en-us/azure/sentinel/sentinel-analytic-rules-creation), [entity reference](https://learn.microsoft.com/en-us/azure/sentinel/entities-reference), [scheduling limits](https://learn.microsoft.com/en-us/azure/sentinel/scheduled-rules-overview) and [ingestion delay guidance](https://learn.microsoft.com/en-us/azure/sentinel/ingestion-delay). These are InPreview content templates, without deployment credentials or an automatic publisher. InPreview describes maturity. It does not disable a deployed rule.

| Rule | Review before deployment | Eligible fixture rows |
|---|---|---:|
| D01 | 15m / 30m. Medium. Bind tenant and account. Review all non-exempt triples. | 4 |
| D02 | 1h / 14d. High for matches that also share an IP. The base hunt retains app-only matches. Shared egress still weakens attribution. | 1 |
| D03 | 1h / 7d. High for a new external route only. Replace example.invalid with the complete accepted domain inventory. Use actual tenant and target exceptions. | 2 |
| D09 | 15m / 1h. Medium. Keep grants under manual ownership until resource and grantee are resolved. | 5 |
| D10 | 1h / 14d. High. The latest two hours overlap consecutive runs. History excludes those two hours. Confirm resource-specific auditing. | 3 |

Use the reviewed YAML query block, including its final filter, in a new **disabled** scheduled rule. Configure documented cadence, greater than zero threshold, severity and available entity mappings. Copy local settings to the pilot only. Keep D03 actor and D09 target IDs in evidence until a trustworthy mapping exists. For D10 an empty connector list means resource diagnostics must be set up independently. The portal’s [template import](https://learn.microsoft.com/en-us/azure/sentinel/import-export-analytics-rules) takes ARM JSON. The YAML is source for review or conversion.

In an isolated lab with external response actions detached, use authorized pre-existing test telemetry. Enable the lab copy for two overlap cycles. Validate rule health, entity mapping, workspace incident links and queue ownership. A replay does not feed the scheduled rule. If the source has no safe representative event, mark routing blocked. Overlap can rediscover events. Use package keys to reconcile existing cases and update supporting evidence. Verify actual incident grouping in the portal. A query row is not a guaranteed distinct alert.

Keep D04–D08 in [Advanced Hunting](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-overview). Check [custom detection requirements](https://learn.microsoft.com/en-us/defender-xdr/custom-detection-rules) separately before any conversion. D11 exceeds the scheduled window. D12 depends on a specific gateway and identity mapping. No template silently changes either into a production signal.

## Analyst and automation boundaries

- **Automatic enrichment.** A [Sentinel automation rule](https://learn.microsoft.com/en-us/azure/sentinel/automate-incident-handling-with-automation-rules) can call an authorized Logic App to collect related case IDs, scoped sign-in metadata, device owner, approved changes and internal IP context. Use a read-only identity, idempotency key and bounded retries. Redact URLs and identifiers in notifications. Link to restricted evidence. Treat all incident text as untrusted input.
- **Analyst approval.** Verify intent out of band. Have Messaging use Defender for Office 365, when licensed, to scope related recipients and inspect message trace. Confirm unauthorized changes before removing rules, revoking grants or [revoking sessions](https://learn.microsoft.com/en-us/entra/identity/users/users-revoke-access). Review residual application sessions.
- **Incident lead approval.** For confirmed compromise, coordinate any account suspension, Defender endpoint isolation, release hold or secret rotation with the owner. Check business dependencies, record authorization, test recovery and verify the outcome. Never trigger these actions from a speed, volume or AI attribution score.
- **Rollback.** Disable the pilot, restore the last reviewed configuration, preserve evidence and reconcile in-flight cases. Re-enable only after replay, telemetry and ownership pass. For payment diversion route to Treasury immediately through a known channel.

## Decision measures

Track adjudicated actionable cases / reviewed cases, benign findings / reviewed findings, valid positive tests detected / valid positive tests, blocked cases, duplicates, event-to-triage time and analyst minutes. A benign share is not a population false-positive rate. Report denominators, incomplete history and sample selection. Agree on an alert budget before the pilot. Review missed known incidents and exceptions quarterly.
