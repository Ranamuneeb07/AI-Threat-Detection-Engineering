"""Small fixture-specific Python oracles. No network, Kusto engine or live data."""
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import json
from statistics import median

root = Path(__file__).resolve().parents[1]
cases = "ABCDEFGH"
T = datetime(2026,12,10,12)
def tm(m): return T + timedelta(minutes=m)
def fmt(t): return t.strftime("%H:%M")
minutes = fmt
def mins(t,u): return (t-u).total_seconds()/60
def load(i):
    data=json.loads((root / f"detections/D{i:02}/fixtures.json").read_text(encoding="utf-8"))
    for rows in data.values():
        for row in rows:
            for key in ("Timestamp","TimeGenerated"):
                if key in row: row[key]=datetime.fromisoformat(row[key].rstrip("Z"))
    return data

D = allinputs = {i:load(i) for i in range(1,13)}
Q = range(1,6)
computed={i:defaultdict(list) for i in Q}
# Independently derive a compact expected result from the event objects.
a=allinputs[1]
events=a['SigninLogs']+a['AADNonInteractiveUserSignInLogs']
groups=defaultdict(set)
for r in events:
 c,t,app=r['UserId'],r['TimeGenerated'],r['AppId']
 if t<=tm(-30) or t>T or r['AuthenticationProtocol']!='deviceCode' or r['ResultType']!='0' or not app:continue
 if c in 'BD' and app=='app-a':continue
 groups[c,t.replace(minute=(t.minute//15)*15),app].add(r['Id'])
for (c,t,app),g in groups.items():computed[1][c].append(f'{minutes(t)} {app} {len(g)}')
a=allinputs[2]
for r in a['AADNonInteractiveUserSignInLogs']:
 c=r['UserId']
 if r['TimeGenerated']<=tm(-120):continue
 history=defaultdict(set)
 for p in a['AADNonInteractiveUserSignInLogs']:
  if p['UserId']==c and tm(-14*1440)<p['TimeGenerated']<=tm(-120):
   history[p['AutonomousSystemNumber']].add(p['TimeGenerated'].date())
 if max(map(len,history.values()))<3 or r['AutonomousSystemNumber'] in history:continue
 for m in a['OfficeActivity']:
  if r['UserPrincipalName']!=m['UserId'] or m['OfficeTenantId']!=r['AADTenantId']:continue
  if not timedelta(0)<=m['TimeGenerated']-r['TimeGenerated']<=timedelta(minutes=30):continue
  ip=m['ClientIP'].split(':')[0]==r['IPAddress']
  app=m['ClientAppId']==r['AppId']
  if ip or app:computed[2][c].append(m['OfficeId']+' '+('BOTH' if ip and app else 'IP' if ip else 'APP')+' '+minutes(m['TimeGenerated']))
prior=set()
for r in sorted(allinputs[3]['OfficeActivity'],key=lambda r:r['TimeGenerated']):
 if r['ResultStatus']=='Failed':continue
 raw=json.loads(r['Parameters'])[0]['Value']
 if not raw:continue
 for token in raw.split(';'):
  dest=token.strip() if '@' in token else 'unresolved'
  if dest.endswith('@lab.invalid') or (r['MailboxOwnerUPN']=='e@lab.invalid' and dest=='red@outside.invalid'):continue
  pair=(r['MailboxOwnerUPN'],dest)
  if r['TimeGenerated']<=tm(-120):
   prior.add(pair);continue
  status='Resolve manually' if dest=='unresolved' else 'Repeated external change' if pair in prior else 'New external route'
  computed[3][r['OfficeId']].append(status+' '+dest)
a=allinputs[4]
for w in a['DeviceFileEvents']:
 c=w['DeviceId']
 if w['Timestamp']<=tm(-1500):continue
 if len({f['DeviceId'] for f in a['DeviceFileEvents'] if f['FileName']==w['FileName'] and f['Timestamp']<=tm(-1500)})>=3:continue
 found=None
 for s in a['DeviceLogonEvents']:
  if s['DeviceId']!=c:continue
  for p in a['DeviceProcessEvents']:
   if any(p[k]!=s[k] for k in ['DeviceId','LogonId','AccountSid']):continue
   if not w['Timestamp']<=s['Timestamp']<=p['Timestamp']<=w['Timestamp']+timedelta(hours=24):continue
   if p['Timestamp']>s['Timestamp']+timedelta(minutes=10):continue
   if w['FolderPath']+'\\'+w['FileName'] in p['ProcessCommandLine']:found=p['Timestamp']
 if w['Timestamp']<=tm(-60) and not found:continue
 tag='Path seen at logon '+minutes(found) if found else 'Resolve shortcut -' if w['FileName'].endswith('.lnk') else 'Write only -'
 computed[4][c].append(tag+' '+str(w['ReportId']))
a=allinputs[5]
for e in a['AlertEvidence']:
 c=e['AlertId']
 al=next(r for r in a['AlertInfo'] if r['AlertId']==c)
 roots=[p for p in a['DeviceProcessEvents'] if all(p[k]==e[k] for k in ['DeviceId','ProcessCommandLine','SHA1']) and timedelta(0)<=al['Timestamp']-p['Timestamp']<=timedelta(hours=2)]
 if len(roots)!=1:continue
 root=roots[0];t=root['Timestamp'];key=root['ProcessUniqueId']
 tree={key}|{p['ProcessUniqueId'] for p in a['DeviceProcessEvents'] if p['InitiatingProcessUniqueId']==key}
 networks=[r for r in a['DeviceNetworkEvents'] if r['DeviceId']==e['DeviceId']]
 seen={r['RemoteUrl'] for r in networks if t-timedelta(days=14)<=r['Timestamp']<t}
 for r in sorted(networks,key=lambda r:r['Timestamp']):
  if r['RemoteUrl'] in seen or r['InitiatingProcessUniqueId'] not in tree or not t<=r['Timestamp']<=t+timedelta(minutes=15):continue
  seen.add(r['RemoteUrl'])
  computed[5][c].append(r['InitiatingProcessUniqueId']+' '+minutes(r['Timestamp'])+' '+str(r['ReportId']))

Q = range(6,13)
hits={i:defaultdict(list) for i in Q}
# D06: reconstruct ancestry from the synthetic process keys.
for c in cases:
 p=[r for r in D[6]['DeviceProcessEvents'] if r['DeviceId']==c]
 ix={r['ProcessUniqueId']:r for r in p}
 for child in p:
  cmd=child['ProcessCommandLine'].split()
  if '-g' not in cmd:continue
  par=ix.get(child['InitiatingProcessUniqueId'])
  if par and par['FileName']=='cmd.exe':par=ix.get(par['InitiatingProcessUniqueId'])
  if not par or not 0<=mins(child['Timestamp'],par['Timestamp'])<=10:continue
  if par['ProcessCommandLine'].split()[-1]+'|'+cmd[-1]=='pt-root@1.0.0|pt-ok@2.0.0':continue
  writes=[f['Timestamp'] for f in D[6]['DeviceFileEvents'] if f['InitiatingProcessUniqueId']==child['ProcessUniqueId'] and f['DeviceId']==c and 0<=mins(f['Timestamp'],child['Timestamp'])<=10]
  hits[6][c].append(fmt(child['Timestamp'])+' '+(fmt(min(writes)) if writes else '-'))
def burst(i,c):
 rows=[r for r in D[i]['DeviceProcessEvents'] if r['DeviceId']==c]
 def kind(r):
  if 'groups' in r['ProcessCommandLine']:return 'groups'
  return {'whoami.exe':'users','hostname.exe':'hosts','ipconfig.exe':'network'}[r['FileName']]
 live=[r for r in rows if r['Timestamp']>tm(-90)]
 for a in sorted(live,key=lambda r:r['Timestamp']):
  valid=[r for r in live if r['InitiatingProcessUniqueId']==a['InitiatingProcessUniqueId'] and r['AccountSid']==a['AccountSid'] and 0<=mins(r['Timestamp'],a['Timestamp'])<=5]
  ks={kind(r) for r in valid}
  rare={k for k in ks if len({r['Timestamp'].date() for r in rows if r['Timestamp']<=tm(-90) and kind(r)==k and r['InitiatingProcessFileName']==a['InitiatingProcessFileName'] and a['AccountSid']==r['AccountSid']})<3}
  if len(ks)>=3 and rare:return max(r['Timestamp'] for r in valid),len(ks),len(rare),a['AccountSid']
for c in cases:
 b=burst(7,c)
 if b:hits[7][c].append(f'{fmt(b[0])} {b[1]} {b[2]}')
 b=burst(8,c)
 if not b:continue
 snap=next(r for r in D[8]['DeviceNetworkInfo'] if r['DeviceId']==c)
 ip=json.loads(snap['IPAddresses'])[0]['IPAddress']
 rows=[r for r in D[8]['DeviceLogonEvents'] if ip==r['RemoteIP'] and b[3]==r['AccountSid']]
 prev={r['DeviceId'] for r in rows if r['Timestamp']<=tm(-90)}
 curr=[r for r in rows if r['DeviceId'] not in prev and 0<=mins(r['Timestamp'],b[0])<=20 and 0<=mins(r['Timestamp'],snap['Timestamp'])<=120]
 n=len({r['DeviceId'] for r in curr})
 if n>=2:
  r=max(curr,key=lambda r:r['Timestamp'])
  hits[8][c].append(f"{fmt(r['Timestamp'])} {n} {r['DeviceId']}")
grants=defaultdict(set)
for r in D[9]['AuditLogs']:
 if r['Result']!='success':continue
 for t in r['TargetResources']:
  for v in t['modifiedProperties']:
   for x in set(v['newValue'].lower().split())-set(v['oldValue'].lower().split()):
    if not x.startswith(('mail.','files.','sites.')):continue
    if (t['id'],x,r['OperationName'])==('D','mail.read','Add delegated permission grant'):continue
    grants[t['id'],x].add(r['Id'])
for (c,x),ids in grants.items():hits[9][c].append(f'{x} {len(ids)}')
reads=defaultdict(list)
for r in D[10]['AZKVAuditLogs']:
 cl=r['Identity'].get('claim',r['Identity'])
 if not cl or r['HttpStatusCode']!=200:continue
 reads[r['_ResourceId'],next(iter(cl.values()))].append((r['TimeGenerated'],r['RequestUri'].split('/')[4]))
for (v,k),rows in reads.items():
 if min(rows)[0]<=tm(-120):continue
 for t,_ in sorted(rows):
  span=[r for r in rows if 0<=mins(r[0],t)<=10]
  n=len({x for _,x in span})
  if n>=5:
   hits[10][k[-1].upper()].append(f'{fmt(t)} {fmt(max(span)[0])} {n}');break
# D11: emulate minute records, then require complete slots before aggregating.
total=0
for r in D[11]['AzureMetrics']:
 c=r['ScenarioID']; vals=[]
 for q in (0,1):
  hist=[]
  for day in range(r['HistoryDays'], -1,-1):
   ms=[(tm(-45+q*15+k-day*1440), r['TypicalSum'] if day else r['FirstSum' if q==0 else 'SecondSum']) for k in range(15)]
   ms=[(t,val if j==0 else 0) for j,(t,val) in enumerate(ms)]
   if not day and q and c=='E':ms.pop()
   if not day and q and c=='F':ms.append((ms[0][0],0))
   total+=len(ms)
   if len(ms)!=15 or len(dict(ms))!=15:continue
   x=sum(y for _,y in ms)
   if day:hist.append(x)
   elif len(hist)>=14 and median(hist)>0 and x>=100 and x>3*median(hist):vals.append(x)
 if len(vals)==2:hits[11][c].append(f"{vals[0]} {vals[1]} {len(hist)}")
assert total == 3570
for u in D[12]['CommonSecurityLog']:
 c=u['SourceUserName'][0].upper()
 if u['DeviceAction']!='ALLOW':continue
 rows=[r for r in D[12]['OfficeActivity'] if r['UserId']==u['SourceUserName'] and r['SensitivityLabelId']=='lab-label' and (not u['DeviceCustomString1'] or u['DeviceCustomString1']==r['MachineId'])]
 for a in rows:
  if not 0<=mins(u['TimeGenerated'],a['TimeGenerated'])<=30:continue
  span={r['OfficeObjectId'] for r in rows if 0<=mins(a['TimeGenerated'],r['TimeGenerated'])<=15}
  if len(span)>=3:
   hits[12][c].append(f"{fmt(u['TimeGenerated'])} {len(span)} "+('linked' if u['DeviceCustomString1'] else 'user-only'));break

results = {**computed, **hits}
