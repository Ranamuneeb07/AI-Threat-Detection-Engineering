# AI-Threat-Detection-Engineering

Behavioral detections and reproducible Purple Team exercises for Microsoft Sentinel and Defender XDR. Start with a question an analyst can answer. Did an unexpected authorization lead to mailbox access? Did a trusted update leave a script that later ran? Did a workload read several different secrets?

**Release candidate · 12 detection packages · 5 Sentinel preview templates · 96 simulated cases.** The offline Python comparison matched the supplied expectations. KQL execution, real telemetry, alert delivery and operational precision still require a Microsoft lab. No automation deploys rules or changes access.

[Research report](docs/research.docx) · [Evidence and references](docs/research.md) · [Coverage matrix](docs/coverage.md) · [Validation record](docs/QA.md)

## Why these signals

[Microsoft’s EvilTokens investigation](https://www.microsoft.com/en-us/security/blog/2026/09/22/unmasking-eviltokens-getting-to-the-root-of-device-code-phishing/) motivates the identity and mail sequence. [Microsoft’s SerDia investigation](https://www.microsoft.com/en-us/security/blog/2026/12/14/agentic-offensive-framework-used-software-supply-chain-attack-affecting-hundreds/) shows why later execution matters. [Google and Mandiant](https://cloud.google.com/blog/topics/threat-intelligence/from-prompting-to-autonomy-the-evolution-of-adversarial-ai) describe cloud abuse and agent workflows. [Anthropic](https://www.anthropic.com/news/disrupting-AI-espionage) reported delegated discovery. [Cline](https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm) documented an unauthorized package release. These observations motivate behavioral tests. None of the twelve queries independently identifies AI involvement.

## Coverage

P1 is the initial pilot, P2 expands coverage and P3 is research. Review severity applies to the hunt. A scheduled template can deliberately narrow the findings and use a different severity. Times below are frequency / lookback.

| Package | Question or behavior | Priority | Native surface | Review | Scheduled preview |
|---|---|---|---|---|---|
| [D01](detections/D01/) | Device-code authorization outside inventory | P1 | Sentinel | Medium | Medium · 15m / 30m |
| [D02](detections/D02/) | New network followed by mailbox access | P1 | Sentinel | Medium | High · 1h / 14d |
| [D03](detections/D03/) | External forwarding configuration | P1 | Sentinel | Medium | High · 1h / 7d |
| [D04](detections/D04/) | Updater write and possible logon execution | P1 | XDR | Medium | Manual hunt |
| [D05](detections/D05/) | Credential alert with new outbound contact | P1 | XDR | High | Manual hunt |
| [D06](detections/D06/) | Unexpected nested global npm installation | P2 | XDR | Medium | Manual hunt |
| [D07](detections/D07/) | Rapid discovery under one parent | P2 | XDR | Medium | Manual hunt |
| [D08](detections/D08/) | New remote logons after discovery | P2 | XDR | High | Manual hunt |
| [D09](detections/D09/) | Sensitive application permission added | P2 | Sentinel | Medium | Medium · 15m / 1h |
| [D10](detections/D10/) | New caller reading multiple vault secrets | P2 | Sentinel | High | High · 1h / 14d |
| [D11](detections/D11/) | Azure OpenAI request surge | P3 | Sentinel | Low | Manual hunt |
| [D12](detections/D12/) | Sensitive downloads followed by an AI upload | P3 | Sentinel | Informational | Manual hunt |

## Try a simulation

1. Open [D01 validation](detections/D01/validation.md) and its [replay](detections/D01/replay.kql). Use an authorized Sentinel Logs or Azure Monitor Logs editor. Copy the entire file into a new query tab. No live source tables are read.
2. Run all statements together. Expect eight rows A through H, each marked PASS. In another copy replace everything from the scoring marker onward with `ptHits`. Expect four raw findings for D01. Check the entity and time values in the plan.
3. Repeat one folder at a time. Twelve replays should give 96 passing verdicts and 42 findings **before** scheduled filters. Negative cases with zero findings are part of the test. Do not use simulations as scheduled queries.

## Try a native detection

Read the [telemetry guide](docs/telemetry.md). Use least-privilege query access to the appropriate workspace or Defender portal, the required workload licenses and enough retention for the full lookback. First verify the connector with the package’s `preflight.kql`. Then configure a copy of `query.kql` using its README and the [implementation guide](docs/implementation.md). Keep the original available for comparison. D03 and D12 require local settings. D04 ships with a single example updater.

Sentinel templates use the [content authoring format](https://learn.microsoft.com/en-us/azure/sentinel/sentinel-analytic-rules-creation). Use the reviewed query and settings in a disabled lab rule. The portal import feature accepts [ARM templates](https://learn.microsoft.com/en-us/azure/sentinel/import-export-analytics-rules). Do not upload these YAML files to that import dialog. Defender packages are Advanced Hunting queries. D11 and D12 remain manual.

## Repository map

- `detections/D01/` through `D12/` each contain a README, native query, source probe, validation plan, fixtures, test configuration, replay and expected results. Five also include `rule.yaml`.
- `docs/` contains the Word report, sources, schema snapshot, catalog, validation record, blank scorecard, deployment guidance and limitations.
- `tools/` contains a replay builder, independent fixture calculations, package checks and an optional KQL result comparator.
- `.github/workflows/checks.yml` runs offline checks on a hosted runner with read-only repository access. No tenant credentials are needed.

## Local checks

From the extracted repository root use Python 3.10 or newer with the standard library.

```sh
python -B tools/check.py
```

To modify a case, edit the approved synthetic inputs and independently review the expected result. Run `python -B tools/replay.py` to rebuild the replays and inspect the changes before rerunning the checks. The models are specific to these fixtures. Update them separately when intended behavior changes. To check an exported replay CSV, run `python -B tools/compare.py D01 /path/to/scores.csv`. Keep exports outside Git.

## Limits and contribution

A passing simulation cannot measure false positives, validate security product licensing or establish attacker intent. D05 needs evidence to link a process to an alert. D08 needs trustworthy address history. D11 lacks caller identity. D12 needs independent content evidence. Read [limitations](docs/limitations.md) and [security reporting](SECURITY.md) before contributing. Submit synthetic examples only. Use the [MIT license](LICENSE) for original project materials. External research remains with its authors.
