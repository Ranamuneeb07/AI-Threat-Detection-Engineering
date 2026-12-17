# AI-Driven Cyber Threats: Real-World Attacks, Detection Engineering & Defensive Strategy

18 December 2026 · [Detection matrix](https://github.com/Ranamuneeb07/AI-Threat-Detection-Engineering/blob/main/README.md) · [Test evidence](https://github.com/Ranamuneeb07/AI-Threat-Detection-Engineering/blob/main/docs/QA.md)

The most useful question after a successful sign-in is often what the account did next. An employee can approve a real session by mistake. An application can request a real permission for an unexpected purpose. A service can export a valid audit record without identifying the person behind it.

## Three decisions for the SOC

| Decision | What would justify it |
|---|---|
| Investigate account misuse | An unexpected authorization, a change in network context and linked mailbox activity. Preserve competing sessions and confirm the user’s intent. |
| Escalate a possible disclosure | Match the originating identity and device to a completed upload. Seek separate evidence linking the actual file before declaring disclosure. |
| Attribute a role to AI | Find a provider investigation, verified model interaction or agent run tied to the action. Speed, fluency and process names are insufficient. |

## What has been tested

Twelve detection packages cover identity, mail, endpoints, application permissions, vault reads and AI services. The 96 base cases produce 47 expected findings in an offline Python model. A second pass changes 20 inputs. Microsoft’s parser checks 53 query variants. No query has been run against a Microsoft security tenant for this release.

Pages 2–4 examine reported incidents. Pages 5–6 explain the detection decisions. Pages 7–8 describe validation, implementation and the evidence needed for escalation.

## What a successful authorization tells us

[Microsoft’s EvilTokens investigation](https://www.microsoft.com/en-us/security/blog/2026/09/22/unmasking-eviltokens-getting-to-the-root-of-device-code-phishing/) describes a phishing service offering AI-assisted customization and mailbox analysis. A recipient could complete a valid device-code flow that authorized someone else’s session. Microsoft linked the campaign to more than 12,000 compromised inboxes across over 10,000 organizations. Those figures measure the campaign’s reach. They cannot show which lure used a model.

### Preserve the competing explanations

A new network followed by Exchange access can reflect travel, a VPN change, a delegate or misuse. D02 keeps distinct sign-in and mail pairs. A later app-only match cannot replace an earlier match on both app and IP. The scheduled version rejects observed shared exits and requires source event IDs. A lightly used shared address can still look unique.

### The payment decision sits outside the SIEM

In January 2024, [Hong Kong Police](https://www.info.gov.hk/gia/general/202406/26/P2024062600192p.htm) received a report of transfers totaling about HK$200 million after an employee joined a video meeting. Police assessed that the meeting used prerecorded manipulated footage. The apparent presence of colleagues reinforced a request. The report does not establish which approval procedures the company had deployed.

Treasury should confirm changes against an existing payee directory and require a second approver. For a suspected transfer, reach the bank through a verified contact immediately. A mailbox audit cannot authenticate a face or voice.

### How to label the incident

Record the confirmed operation first. Separately identify any evidence for model use and whether it affected the outcome. [OpenAI’s disruption reports](https://openai.com/index/disrupting-malicious-ai-uses/) illustrate evidence available to a service provider that may be absent from a customer’s logs.

[CISA’s phishing-resistant MFA guidance](https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf) addresses credential phishing. Review [device authorization restrictions](https://learn.microsoft.com/en-us/entra/identity/conditional-access/policy-block-authentication-flows) separately because a user can approve an unintended session on a genuine page.

## When software can act on untrusted input

### Delegated work in an espionage campaign

[Anthropic](https://www.anthropic.com/news/disrupting-AI-espionage) reported that operators selected targets and used a coding agent to perform parts of a 2025 espionage campaign. It reported around 30 targets and a small number of successful intrusions. The agent also made inaccurate claims. The autonomy estimates and attribution belong to the provider.

The operational lesson is to verify success on the target. Compare D07 discovery with D08 destination logons. Neither Windows query can identify the tool that planned the work. Restrict each agent identity to the tools and resources its job requires.

### A valid release token survived rotation

[Cline](https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm) reported that an unauthorized npm publication in February 2026 installed an additional tool without permission. The team had removed a workflow exposed to prompt injection and had revoked the wrong publishing token. The valid token explains the publication. The entire route from public issue text to token access remains unproven.

Verify revocation against the exact credential identifier. Separate issue handling from publishing jobs and caches. D06 can identify a nested installation. Registry history and the authorized build establish whether the release was expected.

### A trusted updater delivered unexpected files

[Microsoft’s SerDia investigation](https://www.microsoft.com/en-us/security/blog/2026/12/14/agentic-offensive-framework-used-software-supply-chain-attack-affecting-hundreds/) described over a thousand affected devices in December 2026. Attackers changed the collection script repeatedly through a compromised update service. Investigators associated the activity with an agentic framework. Treat that assessment separately from the confirmed file delivery.

Track dormant files across sign-ins. D04 distinguishes an exact path from a file argument. Check script or host records for execution outcomes before claiming that code ran successfully. Pause confirmed bad releases using a tested rollback path.

The three investigations support different conclusions about AI involvement. A campaign using agents, an exposed AI workflow and a framework assessment require different evidence.

## Separate model use from data transfer

### Runtime instructions in malware

[Google Threat Intelligence Group](https://cloud.google.com/blog/topics/threat-intelligence/threat-actor-usage-of-ai-tools) identified PROMPTSTEAL in activity against Ukraine in June 2025. The program contacted a hosted model to obtain commands for local execution. That runtime behavior is direct evidence of a model’s role. The capability to collect documents does not establish the volume of data taken from any particular victim.

Use application controls and retain process ancestry. Look for children, file operations and actual network destinations. A D05 credential alert and an outbound connection can guide triage. Neither event identifies the transferred content.

### Rapid abuse of compromised cloud resources

[Google and Mandiant](https://cloud.google.com/blog/topics/threat-intelligence/from-prompting-to-autonomy-the-evolution-of-adversarial-ai) documented a 2026 credential-harvesting campaign built and run in under six hours using compromised cloud infrastructure, a coding assistant and instructions for agents. Investigators reported thousands of affected third-party credentials. They did not identify the first point of access or establish Azure Key Vault as the source.

D10 adapts the risk to Azure. Review successful reads and the workload owner before rotating secrets. D11 asks a different question about unusual model demand. Check release schedules and caller records before changing capacity.

### Evidence classification

| Classification | Minimum evidence to record |
|---|---|
| AI-assisted behavior | A model interaction linked to malicious work. Name the supported task, such as drafting or runtime instructions. |
| Agentic application activity | A verified tool call, run identifier and outcome linked to a principal. Determine whether the operation was authorized. |
| Conventional behavior | An observed grant, login, process or upload. Keep the AI role unknown unless separate evidence supports it. |

If evidence supports only a framework assessment, record suspected assistance with its source and alternatives. A legitimate agent can also perform an unauthorized action.

## Record the join and its failure conditions

The five scheduled templates narrow or prioritize findings from the corresponding hunts. D11 and D12 remain research queries. The thresholds below are proposed starting points.

| Detection | What qualifies | What still needs verification |
|---|---|---|
| D01 · Device code | A complete success outside a reviewed tenant, user and app inventory. A 30-minute scan includes its start and excludes its end. | Missing IDs and an unconfigured inventory remain visible for coverage. Contact the user independently. |
| D02 · Mail access | A new ASN precedes mailbox access by up to 30 minutes. Keep distinct candidates. The preview needs IP and app agreement. | Review shared exits, delegates and alternate clients. Require evidence beyond a sign-in to infer [token theft](https://attack.mitre.org/techniques/T1528/). |
| D03 · Forwarding | Classify individual rule recipients against accepted domains and earlier routes. Alert on a new external configuration. | Resolve aliases and inspect actual delivery. [Forwarding policy](https://learn.microsoft.com/en-us/defender-office-365/outbound-spam-policies-external-email-forwarding) can block a configured route. |
| D09 · App grants | Compare added text scopes or resolve role IDs using a verified tenant, client and resource binding. | The audited target can be the resource. Verify effective grantee and scope before changing permissions. |
| D10 · Vault reads | Five distinct names in ten minutes. Returning callers also need three unfamiliar names. | Check the caller and release history. Minute-aligned windows can miss a burst close to the limit. |
| D11 · Demand | Two complete 15-minute totals, each at least 100 and above three times its weekday or weekend median. | Check the [exported metric](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics) against the source. One resource total cannot attribute a caller. |
| D12 · Upload | Three labeled objects within 15 minutes, then a completed upload within 30 minutes. Require a matching tenant, user and machine. | Validate gateway mappings and actual file identity. A missing machine is a coverage gap. |

Key sources include [non-interactive sign-ins](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs), [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity), [directory audits](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/auditlogs), [vault audits](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs), [metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azuremetrics) and [gateway events](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/commonsecuritylog). Check retention and the coverage of every join field.

## Follow the process and verify its owner

D04–D08 use native Defender Advanced Hunting tables. Windows telemetry is essential to these designs. An incident forwarded to Sentinel cannot substitute for missing endpoint event records.

| Hunt | Evidence retained | Where the inference stops |
|---|---|---|
| D04 · Startup | Join a rare writer to a device sign-in, then link that logon ID and SID to an interpreter process within ten minutes. | A literal path is weaker than a file argument. Neither proves script completion. Review the release and independent execution evidence. |
| D05 · Contact | Resolve an alert to one process start key. Require contact after the root or direct child starts and within 15 minutes of the root. | A new destination is a triage lead. Confirm the channel and transfer separately before assigning an exfiltration technique. |
| D06 · npm | A global install follows a parent install directly or via one recorded shell. The SID, device and start sequence must agree. | Only an exact pinned package pair can be exempt. Check the registry, release job and installed package. |
| D07 · Discovery | Three categories occur within five minutes. At least one is rare for the immediate parent image, device and account. | An inventory job can behave similarly. Review the change ticket. The wrapper model covers only one observed hop. |
| D08 · Movement | Two new target devices follow a discovery burst within 20 minutes. Reject conflicting observed IP owners at each logon. | Confirm source ownership with independent leases. Shared infrastructure and missing history can weaken attribution. |

### A concrete triage check

In D05’s altered A case, a recorded connection predates its supposed child process. The IDs still look convincing. Reject the link because the chronology is impossible. Verify clock and sensor coverage before expanding the incident.

Check [processes](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-deviceprocessevents-table), [files](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicefileevents-table), [network events](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkevents-table), [logons](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicelogonevents-table), [adapter snapshots](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-devicenetworkinfo-table) and [alert evidence](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-alertevidence-table). The package notes specify the required time ranges.

## What the tests actually demonstrate

Compare a reviewed outcome with an independent calculation before relying on a replay. Then test the KQL engine, native telemetry and analyst handoff separately. Each stage can fail even when the previous stage passed.

| Stage | Evidence in this release | Decision |
|---|---|---|
| Offline behavior | 96 base scenarios produced 47 predicted findings. A second pass reversed inputs and made 20 edits. | Counts and selected field values agreed with the Python models. Multiple or zero findings per case are intentional. |
| Static analysis | Microsoft Kusto.Language analyzed 53 query bodies. Ruby parsed five templates and the workflow. | The first parser run caught a missing Category field in the schema snapshot. Static analysis cannot verify ingestion or service behavior. |
| Lab execution | The repository provides self-contained replays, an optional API runner and a score comparator. | No tenant run is recorded. Require all eight verdicts and check the raw fields for each detection. |
| Operational pilot | Source checks, routing tests and an empty scorecard are included. | Confirm source coverage and historical samples. Test duplicate incidents, approval boundaries and rollback before use. |

### Why the prediction changed

The previous fixture set produced 42 findings. The revision preserves an incomplete identity for review and an additional competing login. It resolves a known role GUID, includes returning vault readers and handles metric duplication. The device-missing upload case drops out. The lower time boundary now counts in D01.

The change from 42 to 47 is not a precision or recall improvement. Some inputs changed alongside the queries. The repository change log and per-case comparisons explain the difference.

## Priorities for the next 6–24 months

These scenarios are planning hypotheses. The cases establish individual capabilities. They do not establish the probability of these combined outcomes.

| Scenario | Why it deserves a test | Control and precaution |
|---|---|---|
| 6–12 months
Payment diversion | Mailbox analysis could help an intruder time a payment change and reinforce it with an impersonated call. | Pair D02 and D03 with a Treasury exercise. Verify changes using a known channel. Keep bank contacts current. |
| 6–12 months
Cloud misuse | Automated discovery and repeated secret access may occur before a billing or access review. | Separate workloads and limit [secret access](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault). Review D10 and D11 independently. Test recovery before changing limits. |
| 12–24 months
Agent disclosure | An assistant could process untrusted text and send content through a permitted connector. | Restrict [agent capabilities](https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility-ai-agent) and external destinations. Require confirmation and trace a run to individual file IDs. |

### 30, 60 and 90 days

**Day 30.** Inventory required fields, licenses and latency. Record missing machine mappings and whether release or agent records can be obtained independently.

**Day 60.** Execute the synthetic tests in an isolated lab and backtest the first five detections. Include approved rollouts, synchronization and remote support. Log failures and blocked tests separately.

**Day 90.** Review confirmed cases, false positives, duplicates and analyst time with each service owner. Promote only tested workflows. Keep D11 and D12 in research pending independent attribution evidence.

Use read-only enrichment by default. Require a verified incident, explicit approval and a recovery owner for access changes, device isolation or key rotation. Source links are embedded beside the relevant claims.
