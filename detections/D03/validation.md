# D03 · Validation

Check B for a prior route, D for an unresolved directory value and H for an external member of a mixed list. The variant adds a second manual row.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 4 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D03. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | New-InboxRule adds an external ForwardTo address. | 1 | New external route red@outside.invalid |
| B | Set-Mailbox repeats the same route after a prior change. | 1 | Repeated external change red@outside.invalid |
| C | Recipient is in lab.invalid. | 0 | NONE |
| D | ForwardingAddress holds an unresolved directory alias. | 1 | Resolve manually unresolved |
| E | Exact approved route for mailbox E. | 0 | NONE |
| F | Exchange reports a failed operation. | 0 | NONE |
| G | The forwarding value is empty. | 0 | NONE |
| H | RedirectTo contains one internal and one external address. | 1 | New external route red@outside.invalid |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| H | Mixed alias and SMTP destination | New external route red@outside.invalid / Resolve manually unresolved |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Resolve rule objects and groups in Exchange. Preserve settings and inspect policy plus message trace for the actual destination. Exceptions include shared queues and approved migrations.

[Scheduled preview](rule.yaml) · High. New external route only. Two eligible fixture rows after domain configuration. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
