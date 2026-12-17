"""Check the synthetic score table exported by the lab analyst."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(detector, rows):
    if detector not in {f"D{n:02d}" for n in range(1, 13)}:
        raise ValueError("Choose D01 through D12.")
    path = ROOT / "detections" / detector / "expected.json"
    expected = {x["case"]: x for x in json.loads(path.read_text(encoding="utf-8"))}
    seen = set()
    for row in rows:
        k = row["Scenario"]
        if k in seen or k not in expected:
            raise ValueError("Extra or duplicate scenario")
        seen.add(k)
        case = expected[k]
        if (row["Detection"] != detector or row["Verdict"] != "PASS"
                or row["Observed"] != case["value"] or row["Expected"] != case["value"]
                or int(row["ActualRows"]) != case["rows"]
                or int(row["ExpectedRows"]) != case["rows"]):
            raise ValueError(f"{detector} case {k} differs from the reviewed expectation")
    if seen != set("ABCDEFGH"):
        raise ValueError("Missing scenarios")
    print(detector, "8/8 score rows match the expected values")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("detector")
    parser.add_argument("csv_file", type=Path)
    options = parser.parse_args()
    with options.csv_file.open(encoding="utf-8-sig", newline="") as stream:
        verify(options.detector, csv.DictReader(stream))

