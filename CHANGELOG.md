# Change log

## 1.2.0 · 18 December 2026

- Added a five-minute offline quick start, validation diagram and [configuration matrix](docs/configuration.md) for all 12 packages.
- Documented [D02 case A](docs/investigation.md) with both candidate sign-ins, delayed input and the alert decision. CI binds the walkthrough against the actual replay in addition to the original 53 checks.
- Added a full-history check for common disclosure patterns and document metadata. The workflow retains read-only repository permissions.
- Corrected the D09 exception comment to include both client and resource. Query behavior and individual rule versions are unchanged.

The 96 offline cases still yield 47 model rows. No live Microsoft service results are claimed. See the [test record](docs/QA.md).

## 1.1 · 18 December 2026

The A–H case identities remain stable. The counts below compare offline model outputs on the two versions of the fixture set. Some inputs changed as well as the queries. The difference is not a measure of recall.

| Detection | Before | Now | Regression focus |
|---|---:|---:|---|
| D01 | 4 | 6 | Inspect H for Incomplete identity and F for an included lower boundary. The variant moves F to the excluded upper edge. |
| D02 | 2 | 3 | A must retain A4 and A6. Only A4 qualifies for the preview. B stays in the hunt at exactly 30 minutes. Compare the variant with the normal run to model late delivery. |
| D03 | 4 | 4 | Check B for a prior route, D for an unresolved directory value and H for an external member of a mixed list. The variant adds a second manual row. |
| D04 | 6 | 6 | A is a file argument. B is only a path argument. E is an unresolved shortcut. The altered filename in the variant must leave a write without a process link. |
| D05 | 3 | 3 | F must reject ambiguous roots. H keeps the earliest contact for the same destination. The variant puts the connection before child creation. |
| D06 | 4 | 4 | B exercises a quoted CLI path and scoped package. F suppresses one pinned pair. Its variant adds a second tool and must return unresolved. |
| D07 | 4 | 4 | G requires a recorded wrapper. H contains four categories. The variants remove the wrapper and replace one network query with a configuration change. |
| D08 | 2 | 2 | E uses a separate historical snapshot. G fails at 121 minutes. The variant places two owners on the same IP and must remove A. |
| D09 | 5 | 6 | D is a fully bound exception. F resolves a synthetic GUID to mail.send. A changed tenant must produce Resolve role. G yields two permissions. |
| D10 | 3 | 4 | E now qualifies as returning with five unfamiliar names. D counts versions once. The variants test a retry and a missing fifth read. |
| D11 | 2 | 3 | E loses a minute. F collapses a duplicate and reports one extra sample. The variants inject a conflicting total and unusually high weekend demand. |
| D12 | 3 | 2 | G has conflicting machines. H has no gateway ID. Both fail. The variants change tenant, remove one file’s ID and restore H’s missing mapping. |

## Query changes

- **D01–D03** use a reviewed inventory switch, retain incomplete sign-ins for coverage, preserve competing login pairs and classify each forwarding token separately. The D02 preview now requires IP and app agreement and excludes observed shared exits. Its severity changed from High to Medium.
- **D04–D06** distinguish exact argument evidence, require connections after child creation and inspect Windows npm arguments and shell chronology. D05 is now a medium investigation lead. No transfer finding is implied.
- **D07–D08** add command context and a verified wrapper hop. D08 carries later windows into target correlation and resolves IP history at each logon. Its review priority is Medium.
- **D09–D10** separate audited target from client and resource, introduce scoped role resolution and replace the vault self-join with at most eleven window contributions per read. Returning callers can qualify. Minute alignment has a documented edge cost.
- **D11–D12** compare weekday or weekend peers, collapse identical export samples and reject inconsistent slots. The upload hunt requires a common tenant and machine on every participating row. User-only results have been removed.

## Engineering changes

Five in-preview templates remain. The schema snapshot adds AuditLogs.Category and two documented gateway columns. The offline checker now validates field types, input perturbations and response parsing. CI runs Kusto.Language binding and YAML parsing. The optional lab runner sends one synthetic query only when explicitly requested. The reports and package READMEs now identify the evidence needed for each conclusion.

Base predictions changed from 42 to 47 raw findings. D01 added two, D02 added one, D09 added one, D10 added one and D11 added one. D12 removed one. See [the exact results](docs/offline-results.csv).
