# Before running a native query

The synthetic replays supply their own inputs. Native queries depend on your data. Start with the [connector and license guide](telemetry.md), select the full lookback in the portal and run each package’s `preflight.kql`. Verify the other tables with a known, authorized event. Record missing inputs as **blocked** on the [scorecard](scorecard.csv).

Keep tenant-specific edits in a private deployment copy. For a scheduled pilot, apply the same changes to the YAML query and preserve its final filter. Never commit real inventories or evidence here.

| Detection | What to configure or verify | What goes wrong if skipped |
|---|---|---|
| [D01](../detections/D01/) | Check both Entra sign-in feeds. Populate `approved` with lowercase tenant, user object and application IDs separated by pipes. Set `inventoryReady` to true only after review. | Default preview emits no alerts. Enabling an empty list flags every complete group. |
| [D02](../detections/D02/) | Compare Entra and Exchange tenant identifiers. Confirm actor UPNs, ASNs, client IDs, event IDs and `MailItemsAccessed`. Populate `knownSharedIPs` with VPN and NAT exits normalized by `parse_ipv6`. | Shared egress can look unique. Incomplete pairs can disappear at the scheduled filter. |
| [D03](../detections/D03/) | Replace `domains` with all accepted lowercase mail domains. Review any exceptions in `approved` per organization, target and recipient. | The sample domain can make internal forwarding appear external. Verify delivery separately. |
| [D04](../detections/D04/) | Review `writers` against local updaters. Validate file, logon and process records. Supply `links` only for verified device and shortcut targets. | The supplied writer list is narrow. An unresolved shortcut says nothing about its target. |
| [D05](../detections/D05/) | Check credential alert categories, process evidence, device IDs, command lines, process start keys and outbound connection coverage. | An ambiguous process link drops out. Network contact alone cannot establish transfer. |
| [D06](../detections/D06/) | Confirm Windows npm command lines, process ancestry and manifest visibility. Limit `approved` to exact versioned root and tool pairs. | Unrecognized arguments can leave a package unresolved. Other package managers fall outside this hunt. |
| [D07](../detections/D07/) | Confirm Windows process events, SID, parent keys and 15 days of history. Compare with routine management jobs. | Missing parents split a burst. Short history can inflate apparent rarity. |
| [D08](../detections/D08/) | Check D07 inputs, adapter snapshots and destination logons. Populate `shared` with normalized NAT, proxy and VPN exits. | An address can have several owners. Check assignment records before attributing movement. |
| [D09](../detections/D09/) | Inspect Entra audit shapes. Populate `bindings` and `roleNames` from verified assignments as shown in the [package notes](../detections/D09/README.md). Review `watched`. Scope exceptions to both principals. | An unresolved GUID stays in the hunt. The scheduled query filters it out. A target ID alone cannot identify the client. |
| [D10](../detections/D10/) | Verify `AZKVAuditLogs` in resource-specific mode, successful `SecretGet` events, caller object claims and name-bearing request paths. Check 14 days of history. | Missing identities drop records. Gaps can make an established workload look new. |
| [D11](../detections/D11/) | Confirm 29 days of one-minute `AzureOpenAIRequests` totals per resource. Reconcile with Azure Monitor and agree on `floorRequests` with the owner. | Conflicting or incomplete slots are discarded. An aggregate series cannot attribute usage to a caller. |
| [D12](../detections/D12/) | Set `labels`, `deniedHosts`, `product`, `uploadClass` and `allowedAction`. Confirm the gateway records completed uploads. Map CEF string 1 to `M365MachineId` and string 2 to `M365TenantId` with matching labels. | Sample values block real matches. All participating rows need the same tenant, user and machine. Correlation cannot identify the uploaded file. |

## Pilot decision

First prove that a known event survives the source and identity filters. Then compare the raw hunt with the scheduled variant where available. If a required field is missing, fix collection or document the gap before reducing thresholds. Follow the [lab procedure](implementation.md) for alert routing, duplicate handling and rollback.
