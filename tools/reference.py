"""Small fixture-specific Python oracles. No network, Kusto engine or live data."""
from collections import defaultdict
from datetime import datetime, timedelta
import json
from statistics import median
cases = 'ABCDEFGH'
T = datetime(2026, 12, 10, 12)

def tm(m):
    return T + timedelta(minutes=m)

def fmt(t):
    return t.strftime('%H:%M')
minutes = fmt

def mins(t, u):
    return (t - u).total_seconds() / 60
from replay import fixtures

def load(i, variant):
    data = fixtures(i, variant)
    for rows in data.values():
        for row in rows:
            for key in ('Timestamp', 'TimeGenerated'):
                if key in row:
                    row[key] = datetime.fromisoformat(row[key].rstrip('Z'))
    return data


def device_authorizations(D, hits):
    a = D[1]
    events = a['SigninLogs'] + a['AADNonInteractiveUserSignInLogs']
    groups = defaultdict(set)
    for r in events:
        c, t, app = (r['UserId'], r['TimeGenerated'], r['AppId'])
        if t < tm(-30) or t >= T or r['AuthenticationProtocol'] != 'deviceCode' or (r['ResultType'] != '0'):
            continue
        if (r['AADTenantId'], c, app) in {('lab', 'B', 'app-a'), ('lab', 'D', 'app-a')}:
            continue
        groups[c, t.replace(minute=t.minute // 15 * 15), app].add(r['Id'])
    for (c, t, app), g in groups.items():
        hits[1][c].append(f"{minutes(t)} {app or 'missing'} {len(g)} " + ('Outside inventory' if app else 'Incomplete identity'))


def mail_access(D, hits):
    from ipaddress import ip_address
    a = D[2]
    rows = a['AADNonInteractiveUserSignInLogs']

    def ipkey(value):
        try:
            return ip_address(value.strip('[]'))
        except ValueError:
            return None
    unique = set()
    for r in rows:
        c, org, t = (r['UserId'], r['AADTenantId'], r['TimeGenerated'])
        if not c or not org or (not tm(-150) < t <= T) or (r['ResultType'] != '0'):
            continue
        history = defaultdict(set)
        for z in rows:
            if (z['UserId'], z['AADTenantId'], z['ResultType']) == (c, org, '0') and tm(-20160) < z['TimeGenerated'] <= tm(-150):
                history[z['AutonomousSystemNumber']].add(z['TimeGenerated'].date())
        if max(map(len, history.values()), default=0) < 3 or r['AutonomousSystemNumber'] in history:
            continue
        peers = {z['UserId'] for z in rows if z['AADTenantId'] == org and z['IPAddress'] == r['IPAddress'] and (z['ResultType'] == '0') and (tm(-150) < z['TimeGenerated'] <= T)}
        for mail in a['OfficeActivity']:
            if (mail['OfficeTenantId'], mail['UserId']) != (org, r['UserPrincipalName']):
                continue
            if not tm(-120) < mail['TimeGenerated'] <= T or not 0 <= mins(mail['TimeGenerated'], t) <= 30:
                continue
            addr = mail['ClientIP']
            if addr.count(':') == 1:
                addr = addr.split(':')[0]
            same_ip = ipkey(addr) is not None and ipkey(addr) == ipkey(r['IPAddress'])
            same_app = bool(r['AppId']) and mail['ClientAppId'] == r['AppId']
            if not (same_ip or same_app):
                continue
            tag = 'BOTH' if same_ip and same_app else 'IP' if same_ip else 'APP'
            sharing = 'shared' if len(peers) > 1 else 'single'
            unique.add((c, f"{mail['OfficeId']} {r['Id']} {tag} {sharing} {fmt(mail['TimeGenerated'])}"))
    for c, v in unique:
        hits[2][c].append(v)


def forwarding(D, hits):
    prior = set()
    for r in sorted(D[3]['OfficeActivity'], key=lambda r: r['TimeGenerated']):
        if r['ResultStatus'] == 'Failed':
            continue
        raw = json.loads(r['Parameters'])[0]['Value']
        if not raw:
            continue
        for token in raw.split(';'):
            dest = token.strip().removeprefix('SMTP:') if '@' in token else 'unresolved'
            if dest.endswith('@lab.invalid') or (r['MailboxOwnerUPN'] == 'e@lab.invalid' and dest == 'red@outside.invalid'):
                continue
            pair = (r['MailboxOwnerUPN'], dest)
            if r['TimeGenerated'] <= tm(-120):
                prior.add(pair)
                continue
            status = 'Resolve manually' if dest == 'unresolved' else 'Repeated external change' if pair in prior else 'New external route'
            hits[3][r['OfficeId']].append(status + ' ' + dest)


def startup_arguments(D, hits):
    a = D[4]
    for w in a['DeviceFileEvents']:
        c = w['DeviceId']
        if w['Timestamp'] <= tm(-1500):
            continue
        if len({f['DeviceId'] for f in a['DeviceFileEvents'] if f['FileName'] == w['FileName'] and f['Timestamp'] <= tm(-1500)}) >= 3:
            continue
        found = None
        for s in a['DeviceLogonEvents']:
            if s['DeviceId'] != c:
                continue
            for p in a['DeviceProcessEvents']:
                if any((p[k] != s[k] for k in ['DeviceId', 'LogonId', 'AccountSid'])):
                    continue
                if not w['Timestamp'] <= s['Timestamp'] <= p['Timestamp'] <= w['Timestamp'] + timedelta(hours=24):
                    continue
                if p['Timestamp'] > s['Timestamp'] + timedelta(minutes=10):
                    continue
                if w['FolderPath'] + '\\' + w['FileName'] in p['ProcessCommandLine'].split(chr(34)):
                    found = p['Timestamp']
                    kind = 'File argument' if ' -File ' in p['ProcessCommandLine'] else 'Path argument'
        if w['Timestamp'] <= tm(-60) and (not found):
            continue
        tag = kind + ' ' + minutes(found) if found else 'Resolve shortcut -' if w['FileName'].endswith('.lnk') else 'Write only -'
        hits[4][c].append(tag + ' ' + str(w['ReportId']))


def credential_connections(D, hits):
    a = D[5]
    for e in a['AlertEvidence']:
        c = e['AlertId']
        al = next((r for r in a['AlertInfo'] if r['AlertId'] == c))
        roots = [p for p in a['DeviceProcessEvents'] if all((p[k] == e[k] for k in ['DeviceId', 'ProcessCommandLine', 'SHA1'])) and timedelta(0) <= al['Timestamp'] - p['Timestamp'] <= timedelta(hours=2)]
        if len(roots) != 1:
            continue
        root = roots[0]
        t = root['Timestamp']
        key = root['ProcessUniqueId']
        tree = {key} | {p['ProcessUniqueId'] for p in a['DeviceProcessEvents'] if p['DeviceId'] == e['DeviceId'] and p['InitiatingProcessUniqueId'] == key}
        networks = [r for r in a['DeviceNetworkEvents'] if r['DeviceId'] == e['DeviceId']]
        seen = {r['RemoteUrl'] for r in networks if t - timedelta(days=14) <= r['Timestamp'] < t}
        for r in sorted(networks, key=lambda r: r['Timestamp']):
            if not any((p['DeviceId'] == r['DeviceId'] and p['ProcessUniqueId'] == r['InitiatingProcessUniqueId'] and (p['Timestamp'] <= r['Timestamp']) for p in a['DeviceProcessEvents'])):
                continue
            if r['RemoteUrl'] in seen or r['InitiatingProcessUniqueId'] not in tree or (not t <= r['Timestamp'] <= t + timedelta(minutes=15)):
                continue
            seen.add(r['RemoteUrl'])
            hits[5][c].append(r['InitiatingProcessUniqueId'] + ' ' + minutes(r['Timestamp']) + ' ' + str(r['ReportId']) + (' Root' if r['InitiatingProcessUniqueId'] == key else ' Child'))


def nested_installs(D, hits):
    for c in cases:
        p = [r for r in D[6]['DeviceProcessEvents'] if r['DeviceId'] == c]
        ix = {r['ProcessUniqueId']: r for r in p}
        for child in p:
            import shlex
            cmd = shlex.split(child['ProcessCommandLine'])
            if not {'-g', '--global'}.intersection(cmd):
                continue
            specs = [x for x in cmd[2:] if '@' in x]
            tool = specs[0] if len(specs) == 1 else 'unresolved'
            par = ix.get(child['InitiatingProcessUniqueId'])
            if par and par['FileName'] == 'cmd.exe':
                if par['Timestamp'] > child['Timestamp']:
                    continue
                par = ix.get(par['InitiatingProcessUniqueId'])
            if not par or child['AccountSid'] != par['AccountSid']:
                continue
            if not par or not 0 <= mins(child['Timestamp'], par['Timestamp']) <= 10:
                continue
            if par['ProcessCommandLine'].split()[-1] + '|' + tool == 'pt-root@1.0.0|pt-ok@2.0.0':
                continue
            writes = [f['Timestamp'] for f in D[6]['DeviceFileEvents'] if f['InitiatingProcessUniqueId'] == child['ProcessUniqueId'] and f['DeviceId'] == c and (0 <= mins(f['Timestamp'], child['Timestamp']) <= 10)]
            hits[6][c].append(fmt(child['Timestamp']) + ' ' + (fmt(min(writes)) if writes else '-') + ' ' + tool)


def discovery_and_logons(D, hits):

    def burst(i, c):
        rows = [r for r in D[i]['DeviceProcessEvents'] if r['DeviceId'] == c]
        links = {r['ProcessUniqueId']: r for r in rows if r['FileName'] == 'cmd.exe'}
        rows = [r for r in rows if r['FileName'] != 'cmd.exe' and '/renew' not in r['ProcessCommandLine']]
        for r in rows:
            parent = links.get(r['InitiatingProcessUniqueId'])
            if parent and r['AccountSid'] == parent['AccountSid'] and (0 <= mins(r['Timestamp'], parent['Timestamp']) <= 5):
                r['InitiatingProcessUniqueId'] = parent['InitiatingProcessUniqueId']

        def kind(r):
            if '/groups' in r['ProcessCommandLine']:
                return 'groups'
            return {'whoami.exe': 'users', 'hostname.exe': 'hosts', 'ipconfig.exe': 'network'}[r['FileName']]
        live = [r for r in rows if r['Timestamp'] > tm(-90)]
        for a in sorted(live, key=lambda r: r['Timestamp']):
            valid = [r for r in live if r['InitiatingProcessUniqueId'] == a['InitiatingProcessUniqueId'] and r['AccountSid'] == a['AccountSid'] and (0 <= mins(r['Timestamp'], a['Timestamp']) <= 5)]
            ks = {kind(r) for r in valid}
            rare = {k for k in ks if len({r['Timestamp'].date() for r in rows if r['Timestamp'] <= tm(-90) and kind(r) == k and (r['InitiatingProcessFileName'] == a['InitiatingProcessFileName']) and (a['AccountSid'] == r['AccountSid'])}) < 3}
            if len(ks) >= 3 and rare:
                return (max((r['Timestamp'] for r in valid)), len(ks), len(rare), a['AccountSid'])
    for c in cases:
        b = burst(7, c)
        if b:
            hits[7][c].append(f'{fmt(b[0])} {b[1]} {b[2]}')
        b = burst(8, c)
        if not b:
            continue

        def owner(row):
            candidates = {x['DeviceId'] for x in D[8]['DeviceNetworkInfo'] if 0 <= mins(row['Timestamp'], x['Timestamp']) <= 120 and any((a['IPAddress'] == row['RemoteIP'] for a in json.loads(x['IPAddresses'])))}
            return next(iter(candidates)) if len(candidates) == 1 else None
        rows = [r for r in D[8]['DeviceLogonEvents'] if b[3] == r['AccountSid'] and owner(r) == c]
        prev = {r['DeviceId'] for r in rows if r['Timestamp'] <= tm(-90)}
        curr = [r for r in rows if r['DeviceId'] not in prev and 0 <= mins(r['Timestamp'], b[0]) <= 20]
        n = len({r['DeviceId'] for r in curr})
        if n >= 2:
            r = max(curr, key=lambda r: r['Timestamp'])
            hits[8][c].append(f"{fmt(r['Timestamp'])} {n} {r['DeviceId']}")


def application_grants(D, hits):
    grants = defaultdict(set)
    role_inventory = {('lab', 'api', '00000000-0000-0000-0000-000000000001'): 'mail.send'}
    bindings = {('lab', 'F1', 'F'): ('f-client', 'api'), ('lab', 'D1', 'D'): ('d-client', 'api')}
    for r in D[9]['AuditLogs']:
        if r['Result'] != 'success':
            continue
        for t in r['TargetResources']:
            for v in t['modifiedProperties']:
                for x in set(v['newValue'].lower().split()) - set(v['oldValue'].lower().split()):
                    party = bindings.get((r['AADTenantId'], r['Id'], t['id']))
                    status = 'Bound' if party else 'Resolve parties'
                    if x.count('-') == 4 and len(x) == 36:
                        x = role_inventory.get((r['AADTenantId'], party[1], x)) if party else None
                        if not x:
                            status = 'Resolve role'
                            x = 'unknown'
                    if not x.startswith(('mail.', 'files.', 'sites.')) and x != 'unknown':
                        continue
                    if party == ('d-client', 'api') and x == 'mail.read' and (r['OperationName'] == 'Add delegated permission grant'):
                        continue
                    grants[t['id'], x, status].add(r['Id'])
    for (c, x, status), ids in grants.items():
        hits[9][c].append(f'{x} {len(ids)} {status}')


def vault_reads(D, hits):
    reads = defaultdict(list)
    for r in D[10]['AZKVAuditLogs']:
        cl = r['Identity'].get('claim', r['Identity'])
        if not cl or r['HttpStatusCode'] != 200:
            continue
        reads[r['_ResourceId'], next(iter(cl.values()))].append((r['TimeGenerated'], r['RequestUri'].split('/')[4]))
    for (v, k), rows in reads.items():
        prior = {x for t, x in rows if t <= tm(-120)}
        rows = [a for a in rows if a[0] > tm(-120)]
        for t in sorted({stamp.replace(second=0, microsecond=0) for stamp, _ in rows}):
            span = [r for r in rows if 0 <= mins(r[0], t) <= 10]
            n = len({x for _, x in span})
            novel = len({x for _, x in span} - prior)
            if n >= 5 and (not prior or novel >= 3):
                hits[10][k[-1].upper()].append(f"{fmt(min(span)[0])} {fmt(max(span)[0])} {n} {('returning' if prior else 'new')} {novel}")
                break


def metric_windows(D, hits):
    for r in D[11]['AzureMetrics']:
        c = r['ScenarioID']
        picked = []
        duplicates = 0
        for quarter in (0, 1):
            start = tm(-45 + 15 * quarter)
            hist = []
            for day in range(r['HistoryDays'], -1, -1):
                slot = start - timedelta(days=day)
                if (slot.weekday() >= 5) != (start.weekday() >= 5):
                    continue
                value = r['TypicalSum'] if day else r['SecondSum' if quarter else 'FirstSum']
                samples = [(j, value if j == 0 else 0) for j in range(15)]
                if day == 0 and quarter and (r['Fault'] == 'missing'):
                    samples.pop()
                if day == 0 and quarter and (r['Fault'] == 'repeat'):
                    samples.append(samples[0])
                if day == 0 and quarter and (r['Fault'] == 'conflict'):
                    samples.append((0, -1))
                bucket = defaultdict(set)
                for minute, v in samples:
                    bucket[minute].add(v)
                if len(bucket) != 15 or any((len(v) != 1 for v in bucket.values())):
                    continue
                total = sum((next(iter(v)) for v in bucket.values()))
                if day:
                    hist.append(total)
                elif len(hist) >= (4 if start.weekday() >= 5 else 10) and median(hist) > 0 and (total >= 100) and (total > 3 * median(hist)):
                    picked.append((total, len(hist)))
                    duplicates += len(samples) - 15
        if len(picked) == 2:
            hits[11][c].append(f'{picked[0][0]} {picked[1][0]} {min((n for _, n in picked))} {duplicates}')


def file_and_upload(D, hits):
    for u in D[12]['CommonSecurityLog']:
        org, device = (u['DeviceCustomString2'], u['DeviceCustomString1'])
        if not org or not device or u['DeviceCustomString2Label'] != 'M365TenantId' or (u['DeviceCustomString1Label'] != 'M365MachineId'):
            continue
        if (u['DeviceProduct'], u['DeviceEventClassID'], u['DeviceAction'], u['DestinationHostName']) != ('lab-gateway', 'transfer-ok', 'ALLOW', 'ai.invalid') or u['SentBytes'] <= 0:
            continue
        rows = [x for x in D[12]['OfficeActivity'] if (x['UserId'], x['OfficeTenantId'], x['MachineId']) == (u['SourceUserName'], org, device) and x['SensitivityLabelId'] == 'lab-label' and (x['ResultStatus'] == 'Succeeded')]
        for anchor in sorted({x['TimeGenerated'] for x in rows}, reverse=True):
            if not 0 <= mins(u['TimeGenerated'], anchor) <= 30:
                continue
            docs = {x['OfficeObjectId'] for x in rows if 0 <= mins(anchor, x['TimeGenerated']) <= 15}
            if len(docs) >= 3:
                c = u['SourceUserName'][0].upper()
                hits[12][c].append(f"{fmt(u['TimeGenerated'])} {len(docs)} {device.lower()}")
                break


def evaluate(variant=False):
    data = {i: load(i, variant) for i in range(1, 13)}
    hits = {i: defaultdict(list) for i in data}
    device_authorizations(data, hits)
    mail_access(data, hits)
    forwarding(data, hits)
    startup_arguments(data, hits)
    credential_connections(data, hits)
    nested_installs(data, hits)
    discovery_and_logons(data, hits)
    application_grants(data, hits)
    vault_reads(data, hits)
    metric_windows(data, hits)
    file_and_upload(data, hits)
    return hits
