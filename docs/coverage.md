# Evidence map

Each ID links to the exact query, source requirements and investigation notes. ATT&CK entries describe the investigative context. The count is the expected number of base replay findings, before any scheduled filter.

| ID | Native sources | ATT&CK | Rows | Owner |
|---|---|---|---:|---|
| [D01](../detections/D01/) | SigninLogs, AADNonInteractiveUserSignInLogs | [T1528](https://attack.mitre.org/techniques/T1528/) | 6 | Identity |
| [D02](../detections/D02/) | AADNonInteractiveUserSignInLogs, OfficeActivity | [T1078.004](https://attack.mitre.org/techniques/T1078/004/), [T1114.002](https://attack.mitre.org/techniques/T1114/002/) | 3 | Identity and Messaging |
| [D03](../detections/D03/) | OfficeActivity | [T1114.003](https://attack.mitre.org/techniques/T1114/003/) | 4 | Messaging |
| [D04](../detections/D04/) | DeviceFileEvents, DeviceLogonEvents, DeviceProcessEvents | [T1547.001](https://attack.mitre.org/techniques/T1547/001/), [T1195.002](https://attack.mitre.org/techniques/T1195/002/) | 6 | Endpoint engineering |
| [D05](../detections/D05/) | AlertInfo, AlertEvidence, DeviceProcessEvents, DeviceNetworkEvents | [T1041](https://attack.mitre.org/techniques/T1041/) (conditional investigation pivot only) | 3 | Endpoint response |
| [D06](../detections/D06/) | DeviceProcessEvents, DeviceFileEvents | [T1195.001](https://attack.mitre.org/techniques/T1195/001/) | 4 | Release engineering |
| [D07](../detections/D07/) | DeviceProcessEvents | [T1033](https://attack.mitre.org/techniques/T1033/), [T1087](https://attack.mitre.org/techniques/T1087/), [T1069](https://attack.mitre.org/techniques/T1069/), [T1082](https://attack.mitre.org/techniques/T1082/), [T1016](https://attack.mitre.org/techniques/T1016/) | 4 | Endpoint operations |
| [D08](../detections/D08/) | DeviceProcessEvents, DeviceNetworkInfo, DeviceLogonEvents | [T1021](https://attack.mitre.org/techniques/T1021/), [T1078.002](https://attack.mitre.org/techniques/T1078/002/) | 2 | Identity and Endpoint |
| [D09](../detections/D09/) | AuditLogs | [T1098.003](https://attack.mitre.org/techniques/T1098/003/) | 6 | Identity governance |
| [D10](../detections/D10/) | AZKVAuditLogs | [T1555.006](https://attack.mitre.org/techniques/T1555/006/) | 4 | Cloud platform |
| [D11](../detections/D11/) | AzureMetrics | [T1496.004](https://attack.mitre.org/techniques/T1496/004/) | 3 | AI service owner |
| [D12](../detections/D12/) | OfficeActivity, CommonSecurityLog | [T1530](https://attack.mitre.org/techniques/T1530/), [T1567](https://attack.mitre.org/techniques/T1567/) | 2 | Data protection |
