# Quality record · 18 December 2026

**Release candidate for review.** All production statuses remain unverified. The source files contain no deployment credentials. Hosted results are recorded separately on the repository’s Actions page.

| Check | Outcome | Boundary |
|---|---|---|
| Package inventory | 12 complete packages, five preview YAML rules, 36 standalone KQL files | Native query, preflight and self-contained replay per ID. |
| Synthetic reference calculation | 96/96 expected strings and counts matched the offline Python models. 42 raw findings. | These small independent calculations cover the supplied inputs only. They do not interpret KQL. |
| Regeneration | Replays match their native KQL after local source, settings, final binding and clock substitutions. | D11 expands eight resource plans into 3,570 minute rows. Kusto evaluation remains pending. |
| Static KQL review | Delimiter, statement, source and output checks plus manual review of time, joins and projection | No Kusto compiler was available. Schema existence cannot confirm tenant ingestion or populated values. |
| Source and ATT&CK review | Selected fields and types checked against Microsoft Learn for 14 tables. Technique links checked against MITRE. | Dynamic property paths, tenant values, current entitlements and actual attack attribution require independent confirmation. |
| YAML and workflow | Local restricted-grammar parsing, schedule, threshold, query parity and safety checks | General YAML parsing with Ruby Psych is included in CI. Hosted workflow, Sentinel content validation and portal deployment remain pending. |
| Documentation and hygiene | Local links, synthetic identifiers, archive integrity, DOCX metadata and common secret patterns reviewed | Limited checks cannot guarantee absence of sensitive content. A maintainer should review staged files before publication. |

## Reproduce and extend the evidence

Run `python -B tools/check.py` from the repository root. The calculation compares actual Python results with each expected case. See [offline results](offline-results.csv). The separate [blank scorecard](scorecard.csv) tracks Microsoft lab outcomes. The [coverage matrix](coverage.md) gives per-package totals.

Run each replay in lab Logs. Export only its synthetic score table as UTF-8 comma-separated CSV, with the original column names. Keep it outside the project. Check using `python -B tools/compare.py D01 "/path/to/export.csv"` and the corresponding ID. The comparator rejects missing, duplicate and extra cases, changed expectations, incorrect counts or verdicts. Compare the raw fields separately. This cannot authenticate the origin of an export.

## Changes from the earlier packages

- D02 uses a bounded day set and D03 treats an empty domain inventory as unconfigured. The hourly preview templates narrow the results to IP-linked mail access or a new external route respectively.
- D07 and D08 retain the earliest qualifying start. D09 compares whole scope tokens with an explicit list to reduce partial matches.
- D10 uses two hours of candidates for hourly overlap. The synthetic prior read is now at 10:00 UTC. D12 requires explicit successful download status.
- Recheck the lookup values, schedule and query costs in the target environment. Use the packaged versions together.

## Release decision

Do not represent these as field-tested alerts. Run the hosted checks, review the proposed MIT licensing and sharing rights, confirm owners and use the [pilot gates](implementation.md). A repository may be shared for lab review once authorized. Production rollout requires independent tenant evidence and approval.
