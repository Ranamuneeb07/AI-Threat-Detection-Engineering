# D06 · Nested global npm installation

Identify a second global installation underneath a Windows npm process.

**Defender XDR Advanced Hunting** · P2 · Medium review · Release engineering

## Data sources

[DeviceProcessEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [DeviceFileEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table). Use [preflight.kql](preflight.kql) and the [connector guide](../../docs/telemetry.md).

## Detection logic

Parse Windows argv for node.exe and npm-cli.js. Inspect the install verb, global options, positional candidates and option terminator. Require matching device and SID plus direct ancestry or one observed shell in chronological order within ten minutes. A package.json write within another ten minutes adds context.

[Native query](query.kql) · Lookback / cadence **2h / 1h** · ATT&CK [T1195.001](https://attack.mitre.org/techniques/T1195/001/).

## Deployment status

Manual hunt. No scheduled rule or automated containment. No live validation recorded.

Use exact approved root@version|tool@version pairs. Both versions must be numeric three-part pins. Unknown flags, moving tags and multiple specs never qualify for the exception. Review unsupported commands separately.

## Investigation and limitations

Compare root, bridge, child and registry release records with the authorized job. Build image provisioning and lifecycle hooks can be legitimate.

Limited Windows argv grammar. Environment-based npm settings, other package managers, Linux runners and deeper ancestry are outside scope. A manifest write does not identify its contents.

## Test coverage

[Eight scenarios](validation.md) · [Replay](replay.kql) · 4 expected findings before alert filters.

B exercises a quoted CLI path and scoped package. F suppresses one pinned pair. Its variant adds a second tool and must return unresolved.
