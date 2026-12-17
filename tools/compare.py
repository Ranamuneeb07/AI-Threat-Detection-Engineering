"""Check the synthetic score table exported by the lab analyst."""
import argparse
import csv
from replay import expectations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(detector, rows, variant=False):
    if detector not in {f"D{n:02d}" for n in range(1, 13)}:
        raise ValueError("Choose D01 through D12.")
    expected = {x["case"]: x for x in expectations(int(detector[1:]), variant)}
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
    parser.add_argument("--variant", action="store_true")
    options = parser.parse_args()
    with options.csv_file.open(encoding="utf-8-sig", newline="") as stream:
        verify(options.detector, csv.DictReader(stream), options.variant)
