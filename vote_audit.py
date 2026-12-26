"""Audit six intent predictions per case. No inference or actions."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

LABELS = ("query", "edit", "delete", "stop_edit", "stop_delete")
FIELDS = ["id", "text", "gold"] + [f"v{i}" for i in range(1, 7)]


def read_cases(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != FIELDS:
        raise ValueError("Expected header " + ",".join(FIELDS))
    seen = set()
    for line, row in enumerate(reader, 2):
        if len(row) != len(FIELDS):
            raise ValueError(f"Record {line} needs nine fields")
        key, text, gold, *votes = (value.strip() for value in row)
        if not key or key in seen or not text:
            raise ValueError(f"Record {line} needs a unique ID and nonempty text")
        if any(value not in LABELS for value in [gold, *votes]):
            raise ValueError(f"Record {line} has an unknown label")
        seen.add(key)
        yield key, gold, Counter(votes)
    if not seen:
        raise ValueError("No cases found")


def audit(stream):
    cases = list(read_cases(stream))
    report = {"cases": len(cases), "all_wrong": [], "unanimous_wrong": [],
              "thresholds": {}}
    for key, gold, counts in cases:
        if not counts[gold]:
            report["all_wrong"].append(key)
            if len(counts) == 1:
                report["unanimous_wrong"].append(key)
    for minimum in (4, 5, 6):
        correct = 0
        held, wrong, unsafe = [], [], []
        for key, gold, counts in cases:
            choice, count = counts.most_common(1)[0]
            # Strict majorities are unique. Any tie has at most three votes.
            if count < minimum:
                held.append(key)
            elif choice == gold:
                correct += 1
            else:
                wrong.append(key)
                if gold in ("query", "stop_edit", "stop_delete") and choice in ("edit", "delete"):
                    unsafe.append(key)
        accepted = len(cases) - len(held)
        report["thresholds"][str(minimum)] = {
            "correct": correct, "wrong": wrong, "held": held,
            "false_action": unsafe, "coverage": accepted / len(cases),
            "accepted_accuracy": correct / accepted if accepted else None,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            report = audit(stream)
    except (OSError, csv.Error, ValueError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
