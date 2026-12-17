# D09 · Validation

D is a fully bound exception. F resolves a synthetic GUID to mail.send. A changed tenant must produce Resolve role. G yields two permissions.

1. In a lab Logs editor, run all of [replay.kql](replay.kql). The fixed clock is 10 December 2026, 12:00 UTC. [Input](fixtures.json) and [settings](test.json) are local to the query.
2. Require one PASS for every letter, exactly 6 raw findings and the [expected values](expected.json) below. Replace the scoring block with `ptHits` in a second copy to verify the actual entity and timeline.
3. Build the [variant run](../../docs/implementation.md) for D09. Only the rows in the second table change inputs. Compare all eight outcomes. Fail any missing, additional or incorrect result.

| Case | Setup | Rows | Expected comparison |
|---|---|---:|---|
| A | Add Mail.Read to User.Read. | 1 | mail.read 1 Resolve parties |
| B | Mail.Read is present before and after. | 0 | NONE |
| C | The grant operation fails. | 0 | NONE |
| D | Bound client and resource match an approved operation and permission. | 0 | NONE |
| E | An app actor adds Files.ReadWrite.All. | 1 | files.readwrite.all 1 Resolve parties |
| F | Application role GUID with an audited client and a resource-specific catalog entry. | 1 | mail.send 1 Bound |
| G | Consent adds two watched permissions in one event. | 2 | mail.send 1 Resolve parties / sites.read.all 1 Resolve parties |
| H | Two events add the same Mail.ReadWrite grant. | 1 | mail.readwrite 2 Resolve parties |

## Adversarial replay

| Case | Change | Expected comparison |
|---|---|---|
| F | Tenant mismatch invalidates the role binding | unknown 1 Resolve role |

## Native evidence

Run the [source check](preflight.kql) in Microsoft Sentinel Logs and confirm [field coverage](README.md). Use an approved normal example. Resolve principalId, resourceId and appRoleId against Entra. Verify whether the grant is delegated or application-wide, who approved it and which activity followed. Confirm effective access before revocation.

[Scheduled preview](rule.yaml) · Medium. Exclude unresolved roles and missing tenant or target. Six eligible fixture rows including textual review leads. Follow the [separate handoff test](../../docs/implementation.md) and record blocked sources or missing history explicitly.
