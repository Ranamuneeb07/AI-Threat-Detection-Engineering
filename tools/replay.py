"""Rebuild local KQL simulations. Review the diff before changing expected values."""
from datetime import datetime
from pathlib import Path
import json, re
root = Path(__file__).resolve().parents[1]

def loadfile(f):
    return json.loads(f.read_text(encoding='utf-8'))

def count(v):
    return 0 if v == 'NONE' else len(v.split(' / '))

def literal(v):
    if isinstance(v, datetime):
        return v.strftime('datetime(%Y-%m-%dT%H:%M:%SZ)')
    if type(v) in (list, dict):
        return 'dynamic(' + json.dumps(v, separators=(',', ':')) + ')'
    return json.dumps(v, ensure_ascii=True)

def dataset(name, fields, rows):
    return 'let ' + name + ' = datatable(\n    ' + ',\n    '.join((k + ':' + v for k, v in fields.items())) + '\n)[\n' + ',\n'.join(('    ' + ', '.join((literal(r[k]) for k in fields)) for r in rows)) + '\n];'

def challenges(i):
    return loadfile(root / 'docs/challenges.json')[f'D{i:02}']

def fixtures(i, variant=False):
    rows = loadfile(root / f'detections/D{i:02}/fixtures.json')
    if not variant:
        return rows
    for edit in challenges(i).values():
        table = rows[edit['table']]
        matches = [r for r in table if all((r[k] == v for k, v in edit['where'].items()))]
        if len(matches) != 1:
            raise ValueError(edit['reason'])
        row = matches[0]
        if not set(edit['fields']) <= set(row):
            raise ValueError('Unknown field')
        if edit['action'] == 'drop':
            table.remove(row)
        elif edit['action'] == 'copy':
            table.append({**row, **edit['fields']})
        elif edit['action'] == 'set':
            row.update(edit['fields'])
        else:
            raise ValueError('Unexpected edit')
    return {table: list(reversed(values)) for table, values in rows.items()}

def expectations(i, variant=False):
    rows = loadfile(root / f'detections/D{i:02}/expected.json')
    overrides = challenges(i) if variant else {}
    for row in rows:
        if row['case'] in overrides:
            v = overrides[row['case']]['expected']
            row.update(value=v, rows=count(v))
    return rows


def gen(i, variant=False):
    folder=root / f"detections/D{i:02}"
    params=loadfile(folder/"test.json")
    expected={r["case"]:r["value"] for r in expectations(i, variant)}
    tables=fixtures(i, variant)
    T=datetime.fromisoformat(params["clock"].rstrip("Z"))
    S=params["fields"]
    for name,rows in tables.items():
        for r in rows:
            for field,kind in S[name].items():
                if kind=="datetime": r[field]=datetime.fromisoformat(r[field].rstrip("Z"))
    config=params["settings"]
    last=params["final"]
    key=params["caseKey"]
    suffix=params["detail"]
    series=params.get("series","")
    q=(folder/"query.kql").read_text(encoding="utf-8").strip()
    sources=[]
    for name,rows in tables.items():
        q=re.sub(r'\b'+name+r'\b','pt'+name,q)
        sources.append(dataset('ptPlan' if i==11 else 'pt'+name,S[name],rows))
    if i==11:sources.append(series)
    for k,v in dict(stopAt=literal(T),**config).items():
        q,n=re.subn('(?m)^let '+k+' = .*$',lambda _:f'let {k} = {v};',q)
        assert n==1
    assert q.count('\n'+last)==1
    q=q.replace('\n'+last,'\nlet ptHits = '+last)+';'
    tests=[dict(Test=c,ExpectedRows=count(v),Expected=v) for c,v in expected.items()]
    target=dataset('ptExpected',dict(Test='string',ExpectedRows='long',Expected='string'),tests)
    end=f'''// SCORING BLOCK
{target}
let ptMeasured = ptHits
| project ActualTest={key}, Detail={suffix}
| summarize ActualRows=count(), ValuesSeen=make_set(Detail,32) by ActualTest
| extend Observed=strcat_array(array_sort_asc(ValuesSeen)," / ");
ptExpected
| join kind=fullouter (ptMeasured) on $left.Test == $right.ActualTest
| extend Scenario=coalesce(Test,ActualTest), ActualRows=coalesce(ActualRows,long(0)),
                Observed=coalesce(Observed,"NONE")
| extend Verdict=iff(isnotempty(Test) and ExpectedRows==ActualRows and Expected==Observed,"PASS","FAIL")
| project Detection="D{i:02}", Scenario, Verdict, ExpectedRows, ActualRows, Expected, Observed
| order by Scenario asc'''
    t='\n'.join([f'// D{i:02} synthetic replay. Use a lab Logs editor. Never schedule this file.',
    '// Input rows contain inert strings only. To view raw matches replace the scoring block with ptHits.',
    *sources,'// DETECTION UNDER TEST',q,end])+'\n'
    assert '\n\n' not in t and not any(re.search(r'\b'+name+r'\b',t) for name in S)
    return t

if __name__ == "__main__":
    for i in range(1,13):
        (root/f"detections/D{i:02}/replay.kql").write_text(gen(i),encoding="utf-8",newline="\n")
