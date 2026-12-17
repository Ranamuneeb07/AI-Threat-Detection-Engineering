"""Prepare or execute synthetic KQL only. No tenant queries or deployment."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from uuid import UUID

from compare import verify
from replay import gen, root


def destination(surface, workspace):
    if surface == "defender":
        if workspace:
            raise ValueError("Defender uses the signed-in lab tenant. Omit workspace.")
        return ("https://graph.microsoft.com/v1.0/security/runHuntingQuery",
                "https://graph.microsoft.com")
    if not workspace:
        raise ValueError("Sentinel requires a lab workspace GUID.")
    return (f"https://api.loganalytics.azure.com/v1/workspaces/{UUID(workspace)}/query",
            "https://api.loganalytics.io")


def rows(surface, obj):
    if obj.get("error") or obj.get("partialError"):
        raise ValueError("Service reported an error or partial data")
    if surface == "defender":
        return obj["results"]
    table, = obj["tables"]
    fields = [c["name"] for c in table["columns"]]
    if len(set(fields)) != len(fields):
        raise ValueError("Duplicate result columns")
    return [dict(zip(fields, row, strict=True)) for row in table["rows"]]


def submit(surface, workspace, kql):
    url, audience = destination(surface, workspace)
    cli = shutil.which("az")
    if not cli:
        raise SystemExit("Azure CLI is required for --execute only.")
    body = {"Query": kql} if surface == "defender" else {"query": kql}
    with TemporaryDirectory() as tmp:
        Path(tmp, "body.json").write_text(json.dumps(body), encoding="utf-8")
        response = subprocess.run(
            [cli, "rest", "--method", "post", "--url", url, "--resource", audience,
             "--headers", "Content-Type=application/json", "--body", "@body.json",
             "--output", "json", "--only-show-errors"],
            cwd=tmp, capture_output=True, timeout=240, check=False)
    if response.returncode:
        raise SystemExit("Lab request failed. Check the active tenant, permissions and endpoint. No pass recorded.")
    return rows(surface, json.loads(response.stdout))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", choices=[f"D{i:02}" for i in range(1, 13)] + ["all"])
    parser.add_argument("--variant", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--workspace", help="Lab workspace GUID, Sentinel only")
    parser.add_argument("--surface", choices=["defender", "sentinel"])
    args = parser.parse_args()
    if args.id == "all" and args.execute:
        parser.error("Select one detection per live request.")
    for i in (range(1, 13) if args.id == "all" else [int(args.id[1:])]):
        kql = gen(i, args.variant)
        if args.execute:
            native = "defender" if 4 <= i <= 8 else "sentinel"
            surface = args.surface or native
            if surface == "defender" and native != "defender":
                parser.error("Use Sentinel for this detection.")
            verify(args.id, submit(surface, args.workspace, kql), args.variant)
        else:
            out = root / "local" / ("variants" if args.variant else "baseline")
            out.mkdir(exist_ok=True, parents=True)
            target = out / f"D{i:02}-replay.kql"
            target.write_text(kql, encoding="utf-8", newline="\n")
            print("Prepared", target.relative_to(root))


if __name__ == "__main__":
    main()

