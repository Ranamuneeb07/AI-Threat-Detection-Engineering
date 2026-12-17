# Where these signals fail

| Detection | Evidence boundary |
|---|---|
| [D01](../detections/D01/) | A success does not establish token theft. Adjacent lookbacks overlap. Reconcile record IDs across runs, even if a bucket gains later events. |
| [D02](../detections/D02/) | Low-volume NAT can look unique. Alias changes, aggregated mailbox events and incomplete IP coverage can break attribution. An ASN change cannot prove session replay. |
| [D03](../detections/D03/) | The parser handles common SMTP forms. Quoted separators, aliases and nested groups may require manual resolution. A successful configuration change is not delivery evidence. |
| [D04](../detections/D04/) | A -File argument supports attempted invocation. A process start cannot demonstrate successful script completion. Relative paths, other interpreters and offline logons can be missed. |
| [D05](../detections/D05/) | The root start is a time proxy. A connection proves neither credential collection nor C2 nor exfiltration. T1041 is only a follow-up hypothesis after independent transfer and channel evidence. |
| [D06](../detections/D06/) | Limited Windows argv grammar. Environment-based npm settings, other package managers, Linux runners and deeper ancestry are outside scope. A manifest write does not identify its contents. |
| [D07](../detections/D07/) | Some utilities can perform several actions. Names and selected arguments are an approximation. Deep chains, APIs and incomplete process data are missed. Busy parents increase join cost. |
| [D08](../detections/D08/) | A single observed device can still sit behind NAT. Missing older observations can make a target look new. Lower confidence when network coverage is sparse. Review overlapping bursts once per source and tree. |
| [D09](../detections/D09/) | An empty catalog cannot resolve GUIDs. Audit shapes vary. A textual grant may be visible without reliable parties. T1098.003 applies most directly to roles. A delegated scope requires separate interpretation. |
| [D10](../detections/D10/) | The minute grid trades exact arbitrary-second coverage for bounded expansion. Near-ten-minute bursts crossing grid boundaries can fall between windows. Sets cap at 100. Missing history can inflate novelty. |
| [D11](../detections/D11/) | Weekday and weekend classes do not model holidays or local time shifts. Sparse services can be invisible. Totals cannot identify prompts, keys or actors. The history exceeds the scheduled-rule limit. |
| [D12](../detections/D12/) | Missing or inconsistent keys fail closed. Device and timing agreement cannot show that any specific document was uploaded. Co-timed identical gateway observations may collapse. |
