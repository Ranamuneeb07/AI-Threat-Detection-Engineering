# AI Threat Detection Engineering

Twelve KQL detections for Microsoft Sentinel and Defender XDR. They follow activity across sign-ins, mailboxes, Windows processes, application grants, vaults and AI services. The evidence can show what happened. It rarely establishes who used a model.

**v1.2.0 · Research release** · [Validation record](docs/QA.md) · [Change log](CHANGELOG.md)

| Validation layer | Evidence |
|---|---|
| Offline Python | 96 fixture cases match the expectations. A second pass reorders inputs and applies 20 edits. |
| Static KQL | CI checks 53 query variants and the D02 walkthrough against the relevant schema or synthetic inputs. |
| Live Sentinel and Defender XDR | No tenant execution, alert delivery or production accuracy measurement. |

## Five-minute quick start

Use Git and Python 3.10+ or extract the release ZIP and start at the Python commands. No cloud credentials or Python packages are required. Substitute `python3` or `py -3` if needed.

```sh
git clone --branch v1.2.0 --depth 1 https://github.com/Ranamuneeb07/AI-Threat-Detection-Engineering.git
cd AI-Threat-Detection-Engineering
python -B tools/check.py
python -B tools/lab.py D02 --variant
```

Look for `96 cases matched, 47 findings`. Findings count raw model rows. The second command writes `local/variants/D02-replay.kql` without submitting it. Follow [one mailbox investigation](docs/investigation.md) to see why two plausible sign-ins yield one alert candidate.

## Detection matrix

Preview includes a Sentinel scheduled template. Hunt and Research are manual. Cadence is a suggested review interval. **Read the [configuration matrix](docs/configuration.md) before using native queries.** D01 starts with alerts gated off. D03 and D12 ship with example values.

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

## How validation works

```mermaid
flowchart LR
    F[Fixtures] --> M[Python model]
    F --> R[Synthetic replay]
    Q[Native KQL] --> R
    M --> C[Compare offline]
    E[Reviewed expectations] --> C
    E --> R
    Q --> B[Static KQL checks]
    R --> B
    R -.-> L[Optional tenant lab]
    Q -.-> L
```

CI stops at offline comparison and static analysis. The [lab guide](docs/implementation.md) covers synthetic execution, native telemetry checks and pilot rollback. Keep response actions disconnected during testing.

## Repository guide

- [Detection packages](detections/) contain queries, fixtures, source probes, validation plans and five preview rules. See [sources and ATT&CK mappings](docs/coverage.md).
- [Tools](tools/) generate replays, compute independent model results and compare synthetic scores.
- [Research notes](docs/research.md) and the [Word report](docs/research.docx) distinguish AI involvement from conventional behavior.

Review the [evidence limits](docs/limitations.md), [contribution guide](CONTRIBUTING.md) and [security policy](SECURITY.md) before sharing results. Use synthetic examples only.
