"""Offline regression and packaging checks. No Kusto execution or cloud calls."""
import csv
import io
import json
from pathlib import Path
import re
import sys
import uuid
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from compare import verify
from reference import evaluate
from replay import gen, expectations, challenges

if not __debug__:
    sys.exit("Run checks with Python assertions enabled.")
ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PACK = ROOT / "detections"
IDS = [f"D{n:02}" for n in range(1, 13)]
SCHEDULES = {"D01": ("15m", "30m"), "D02": ("1h", "14d"),
             "D03": ("1h", "7d"), "D09": ("15m", "1h"), "D10": ("1h", "14d")}
FILTERS = {'D09': '\n| where Review != "Resolve role" and isnotempty(AADTenantId) and isnotempty(TargetId)', 'D01': '\n| where Coverage == "Outside inventory"', "D02": "\n| where IPMatch and AppMatch and not(SharedIP) and isnotempty(SignInId) and isnotempty(OfficeId)", "D03": '\n| where Status == "New external route"'}


def read(p):
    return p.read_text(encoding="utf-8")


def data(p):
    return json.loads(read(p))


def static_kql(query):
    stripped = re.sub(r'@"[^"]*"|"(?:[^"\\]|\\.)*"|//[^\n]*', "", query)
    assert '"' not in stripped and stripped.count(";") == len(re.findall(r"(?m)^let ", stripped))
    stack = []
    for c in stripped:
        if c in "([{":
            stack.append(c)
        if c in ")]}":
            assert stack.pop() == "([{"[")]}".index(c)]
    assert not stack and "\n\n" not in query
    assert not re.search(r"(?im)^\s*\.|externaldata\s*[\[(]|https?://", stripped)


def parse_subset(text):
    """Read the project's two-space YAML subset, JSON flow values and final literal."""
    lines = text.splitlines()
    assert lines and "\t" not in text

    def block(i, depth):
        obj = [] if lines[i].lstrip().startswith("- ") else {}
        while i < len(lines):
            line = lines[i]
            indent = len(line) - len(line.lstrip())
            if indent < depth:
                break
            assert indent == depth, line
            if isinstance(obj, list):
                assert line[depth:].startswith("- ")
                lines[i] = " " * (depth+2) + line[depth+2:]
                item, i = block(i, depth+2)
                obj.append(item)
                continue
            key, sep, val = line[depth:].partition(":")
            assert sep and (val == "" or val.startswith(" "))
            key = json.loads(key) if key.startswith('"') else key
            assert re.fullmatch("[a-zA-Z][a-zA-Z0-9-]*", key) and key not in obj
            i += 1
            if not val:
                obj[key], i = block(i, depth + 2)
            elif val == " |":
                assert key == "query" and all(x.startswith("  ") for x in lines[i:])
                obj[key] = "\n".join(x[2:] for x in lines[i:]) + "\n"
                i = len(lines)
            else:
                obj[key] = json.loads(val)
        return obj, i

    result, end = block(0, 0)
    assert end == len(lines)
    return result


def validate_rule(folder, k, native, meta):
    rule = parse_subset(read(folder / "rule.yaml"))
    assert rule["status"] == "InPreview" and rule["kind"] == "Scheduled"
    assert (rule["queryFrequency"], rule["queryPeriod"]) == SCHEDULES[k]
    assert rule["triggerOperator"] == "gt" and rule["triggerThreshold"] == 0
    assert rule["query"].strip() == native.strip() + FILTERS.get(k, "")
    assert rule["name"].startswith(k) and len(rule["name"]) <= 100
    assert len(rule["description"]) <= 255 and len(rule["query"]) < 10000
    assert rule["severity"] in ("Medium", "High")
    assert set(rule["relevantTechniques"]) <= set(meta["techniques"])
    for entity in rule.get("entityMappings", []):
        for item in entity["fieldMappings"]:
            assert item["columnName"] in native.rsplit("| project ", 1)[1]
    actual = {x for conn in rule["requiredDataConnectors"] for x in conn["dataTypes"]}
    assert actual == (set() if k == "D10" else set(meta["tables"]))
    return uuid.UUID(rule["id"])


def compare_models():
    results = evaluate()
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["Detection", "Scenario", "ExpectedRows", "PythonRows",
                     "Expected", "PythonObserved", "PythonCheck"])
    for i, k in enumerate(IDS, 1):
        expected = data(PACK / k / "expected.json")
        assert [x["case"] for x in expected] == list("ABCDEFGH")
        assert set(results[i]) <= set("ABCDEFGH")
        mock = []
        for case in expected:
            c = case["case"]
            vals = sorted(results[i].get(c, []))
            value = " / ".join(vals) or "NONE"
            assert (case["rows"], case["value"]) == (len(vals), value), (k, c, vals)
            writer.writerow([k, c, case["rows"], len(vals), case["value"], value, "PASS"])
            mock.append(dict(Detection=k, Scenario=c, ExpectedRows=case["rows"],
                             ActualRows=len(vals), Expected=case["value"], Observed=value, Verdict="PASS"))
        verify(k, mock)
        for bad in (mock[:-1], mock + mock[:1], mock[:-1] + [dict(mock[-1], ActualRows=999)]):
            try:
                verify(k, bad)
            except ValueError:
                continue
            raise AssertionError("Invalid score table was accepted")
    return output.getvalue()


def challenge_checks():
    observed = evaluate(True)
    count = 0
    for i, k in enumerate(IDS, 1):
        edits = challenges(i)
        assert set(edits) <= set("ABCDEFGH")
        assert set(observed[i]) <= set("ABCDEFGH")
        count += len(edits)
        static_kql(gen(i, True))
        for case in expectations(i, True):
            vals = sorted(observed[i].get(case["case"], []))
            assert (case["rows"], case["value"]) == (len(vals), " / ".join(vals) or "NONE"), (k, case, vals)
    print(f"Reordered-input pass matched. {count} independent edits across 12 suites.")


def history_patterns():
    from history import inspect_text
    for sample in (b"ghp_" + b"a" * 36, b"Password=" + b"x" * 18, b"file:" + b"///path",
                   b"private@" + b"example.test", b"?sig=" + b"A" * 30):
        assert inspect_text(sample)
    assert not inspect_text(b"owner@lab.invalid 123+user@users.noreply.github.com")


def hygiene():
    risk = re.compile(r"gh[pors]_[A-Za-z0-9]{20,}|github_pat_[a-z0-9_]{15,}|AKIA[A-Z0-9]{16}|"
                      r"-----BEGIN [A-Z ]*PRIVATE KEY|[A-Z]:\\Users\\|file:[/]{3}|"
                      r"Bearer\s+[a-z0-9._-]{20,}|eyJ[\w-]{16,}\.|(?:client_secret|password)\s*=\s*[\w-]{12,}", re.I)
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(x in p.parts for x in (".git", "__pycache__", ".venv", "local", "bin", "obj")):
            continue
        assert not p.name.startswith("~$") and not p.is_symlink()
        if p.suffix == ".docx":
            with ZipFile(p) as z:
                assert z.testzip() is None
                for name in z.namelist():
                    assert not any(x in name for x in ("word/comments", "vbaProject", "word/embeddings"))
                    if name.endswith((".xml", ".rels")):
                        raw = z.read(name)
                        ET.fromstring(raw)
                        assert not risk.search(raw.decode("utf-8")), name
        elif p.suffix in (".json", ".md", ".kql", ".csv", ".yaml", ".yml", ".rb", ".py"):
            body = read(p)
            assert not risk.search(body), p
            if p.suffix == ".md":
                for link in re.findall(r"\]\(([^)]+)\)", body):
                    if not link.startswith("https://"):
                        target = (p.parent / link.split("#")[0]).resolve()
                        assert target.is_relative_to(ROOT) and target.exists(), (p, link)


def contracts():
    from datetime import datetime
    from lab import destination, rows
    sample = {"Detection":"D01", "ExpectedRows":0}
    assert rows("defender", {"results":[sample]}) == [sample]
    assert rows("sentinel", {"tables":[{"columns":[{"name":k} for k in sample],
                                        "rows":[list(sample.values())]}]}) == [sample]
    for bad in ({"error": {"code":"PartialError"}}, {"tables":[]}, {"tables":[{"columns":[],"rows":[[1]]}]}):
        try:
            rows("sentinel",bad)
        except ValueError:
            continue
        raise AssertionError("Invalid service response accepted")
    try:
        destination("sentinel","invalid")
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid workspace accepted")
    for k in IDS:
        folder = PACK / k
        spec = data(folder / "test.json")
        samples = data(folder / "fixtures.json")
        for tab, fields in spec["fields"].items():
            for r in samples[tab]:
                assert set(r)==set(fields), (k,tab,"columns")
                for col, kind in fields.items():
                    val = r[col]
                    if kind=="datetime":
                        assert val.endswith("Z")
                        datetime.fromisoformat(val[:-1])
                    elif kind=="dynamic":
                        assert isinstance(val,(list,dict))
                    elif kind in ("int","long"):
                        assert type(val) is int
                    else:
                        assert kind=="string" and isinstance(val,str), (k,tab,col,kind)
        for row in data(folder / "expected.json"):
            assert type(row["rows"]) is int and row["condition"].strip()
            assert row["rows"] == (0 if row["value"]=="NONE" else len(row["value"].split(" / ")))


def release_docs():
    readme = read(ROOT / "README.md")
    setup = read(DOCS / "configuration.md")
    for page in (readme, setup):
        assert re.findall(r"(?m)^\| \[(D\d\d)\]\(", page) == IDS
    case = read(DOCS / "investigation.md")
    expected = data(PACK / "D02/expected.json")[0]["value"]
    assert expected in case
    assert " ".join(FILTERS["D02"].split()[2:]) in " ".join(case.split())
    assert "python -B tools/lab.py D02 --variant" in readme


def main():
    contracts()
    catalog = data(DOCS / "catalog.json")
    schema = data(DOCS / "schema.json")
    assert list(catalog) == IDS and len(schema) == 14
    assert sorted(f.name for f in PACK.iterdir() if f.is_dir()) == IDS
    assert {p.parent.name for p in PACK.glob("*/rule.yaml")} == set(SCHEDULES)
    assert len(list(PACK.glob("*/*.kql"))) == 36
    rules = set()
    for n, k in enumerate(IDS, 1):
        folder, meta = PACK/k, catalog[k]
        for f in ("README.md", "validation.md", "query.kql", "preflight.kql", "test.json",
                  "fixtures.json", "expected.json", "replay.kql"):
            assert (folder/f).stat().st_size > 0
        q = read(folder/"query.kql")
        replay = read(folder/"replay.kql")
        assert gen(n) == replay, (k, "regenerate replay")
        for path in folder.glob("*.kql"):
            static_kql(read(path))
        fields = data(folder/"test.json")["fields"]
        assert set(fields) == set(meta["tables"]) == set(data(folder/"fixtures.json"))
        for table, types in fields.items():
            assert re.search(r"\b"+table+r"\b", q)
            assert not re.search(r"\b"+table+r"\b", replay)
            if k != "D11":
                assert types.items() <= schema[table]["fields"].items(), (k, table)
            else:
                assert all(col in replay for col in schema[table]["fields"])
        assert sum(x["rows"] for x in data(folder/"expected.json")) == meta["rows"]
        if k in SCHEDULES:
            rules.add(validate_rule(folder, k, q, meta))
    assert len(rules) == 5
    assert read(PACK/"D07/query.kql").split("\nbursts\n")[0] == read(PACK/"D08/query.kql").split("\nlet shared")[0]
    ci = parse_subset(read(ROOT/".github/workflows/checks.yml"))
    assert ci["permissions"] == {"contents": "read"}
    steps = ci["jobs"]["verify"]["steps"]
    assert re.fullmatch(r"actions/checkout@[0-9a-f]{40}", steps[0]["uses"])
    assert steps[0]["with"] == {"persist-credentials": False, "fetch-depth": 0}
    assert [x["run"] for x in steps[1:]] == ["python3 -B tools/history.py", "python3 -B tools/check.py", "ruby tools/yaml_check.rb",
                                              "python3 -B tools/lab.py all --variant", "dotnet run --project tools/kusto/Check.csproj"]
    total = sum(x["rows"] for x in catalog.values())
    assert compare_models() == read(DOCS/"offline-results.csv")
    challenge_checks()
    history_patterns()
    release_docs()
    hygiene()
    print("12 packages, 14 schema contracts, 5 rules and 1 workflow checked.")
    print(f"Python fixture models: 96 cases matched, {total} findings. KQL was not executed.")


if __name__ == "__main__":
    main()
