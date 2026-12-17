# Detection coverage

P1 starts the pilot, P2 requires local baselines or owner context and P3 stays in research. A mapping describes the behavior under investigation. Direct observations and conditional interpretations are separated in each package. Counts refer to synthetic query findings before scheduled filters.

| ID | Input tables | ATT&CK context | Expected rows | Owner |
|---|---|---|---:|---|
| [D01](../detections/D01/) | SigninLogs / AADNonInteractiveUserSignInLogs | T1528 | 4 | Identity |
| [D02](../detections/D02/) | AADNonInteractiveUserSignInLogs / OfficeActivity | T1078.004 T1114.002 | 2 | Identity and Messaging |
| [D03](../detections/D03/) | OfficeActivity | T1114.003 | 4 | Messaging |
| [D04](../detections/D04/) | DeviceFileEvents / DeviceLogonEvents / DeviceProcessEvents | T1547.001 T1195.002 | 6 | Endpoint and Release Engineering |
| [D05](../detections/D05/) | AlertInfo / AlertEvidence / DeviceProcessEvents / DeviceNetworkEvents | T1041 | 3 | Endpoint response |
| [D06](../detections/D06/) | DeviceProcessEvents / DeviceFileEvents | T1195.001 | 4 | Release Engineering |
| [D07](../detections/D07/) | DeviceProcessEvents | T1033 T1087 T1069 T1082 T1016 | 4 | Endpoint operations |
| [D08](../detections/D08/) | DeviceProcessEvents / DeviceNetworkInfo / DeviceLogonEvents | T1021 T1078.002 | 2 | Identity and Endpoint |
| [D09](../detections/D09/) | AuditLogs | T1098.003 | 5 | Identity governance |
| [D10](../detections/D10/) | AZKVAuditLogs | T1555.006 | 3 | Cloud platform |
| [D11](../detections/D11/) | AzureMetrics | T1496.004 | 2 | AI service owner |
| [D12](../detections/D12/) | OfficeActivity / CommonSecurityLog | T1530 T1567 | 3 | Data protection |
