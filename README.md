# AI Threat Detection Engineering

Twelve behavioral detections for Microsoft Sentinel and Defender XDR. The project follows what remains visible when an attacker uses a legitimate authorization flow, an updater or an AI service. None of these queries can identify AI authorship.

[Case notes](docs/research.md) · [Word report](docs/research.docx) · [Source and ATT&CK matrix](docs/coverage.md) · [Test record](docs/QA.md)

## Detection matrix

Start with D02 to see how competing sign-ins are preserved, D12 for cross-tenant isolation or D11 for minute-level data quality. Preview means a scheduled Sentinel template is included. All rules need local validation.

| ID | Behavior | Surface | Status | Lookback / cadence |
|---|---|---|---|---|
| [D01](detections/D01/) | Device-code authorization | Sentinel | Preview | 30m / 15m |
| [D02](detections/D02/) | New ASN and mailbox access | Sentinel | Preview | 14d / 1h |
| [D03](detections/D03/) | Forwarding changes | Sentinel | Preview | 7d / 1h |
| [D04](detections/D04/) | Startup path evidence | XDR | Hunt | 16d / 1h |
| [D05](detections/D05/) | Credential alert and contact | XDR | Hunt | 16d / 1h |
| [D06](detections/D06/) | Nested npm installation | XDR | Hunt | 2h / 1h |
| [D07](detections/D07/) | Discovery across categories | XDR | Hunt | 15d / 1h |
| [D08](detections/D08/) | Discovery to remote logons | XDR | Hunt | 15d / 1h |
| [D09](detections/D09/) | Application permissions | Sentinel | Preview | 1h / 15m |
| [D10](detections/D10/) | Vault secret-read burst | Sentinel | Preview | 14d / 1h |
| [D11](detections/D11/) | Model request volume | Sentinel | Research | 29d / 15m |
| [D12](detections/D12/) | Downloads and AI upload | Sentinel | Research | 3h / 30m |

## Reproduce the tests

With Python 3.10 or later, from the repository root run

```sh
python -B tools/check.py
python -B tools/lab.py D12 --variant
```

The first command checks 96 fixture cases against independent Python calculations, then repeats the suites with 20 targeted edits and reversed input order. The second writes a synthetic query under `local/variants/`. Neither command submits a query.

CI also parses the YAML and binds 53 KQL queries with Microsoft Kusto.Language. Live service execution and production alert quality remain unverified.

## Repository layout

- [detections](detections/) contains the native queries, source probes, optional rule templates, input fixtures, expected outcomes and replay plans.
- [tools](tools/) contains the generator, reference models, static checks and opt-in lab runner.
- [docs](docs/) contains the research, telemetry contracts, implementation notes and test evidence.

## Deployment

1. Verify [source coverage](docs/telemetry.md). Run the package’s `preflight.kql` in its native product.
2. Follow the [lab instructions](docs/implementation.md) to compare a synthetic replay and an authorized historical sample.
3. Review local identities, exclusions and duplicate handling. Pilot only the reviewed scheduled variant. Keep hunts separate.

## Known limits

An address is not an owner. A process argument cannot prove completion. A permitted upload cannot identify its contents. See the [limitations by detection](docs/limitations.md), [change log](CHANGELOG.md) and [security policy](SECURITY.md).
