"""Validate the frozen diagnostic-policy comparison and reproduce its numerical references."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text())


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def digest(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def main():
    grades = load("grades.json")
    frozen = load("commitment.json")["sha256"]
    require(frozen == grades["committed_sha256"], "Input commitments disagree")
    for name, expected in frozen.items():
        require(digest(name) == expected, f"Frozen input changed: {name}")
    assignment = load("assignment.json")
    for name, entry in assignment.items():
        report = grades["reports"][name]
        require(digest(name) == entry["sha256"] == report["submission_sha256"], f"Report changed: {name}")
        require(report["total"] == 10 and report["maximum"] == 10, f"Unexpected saved grade: {name}")
        print(f"{entry['workflow']}: {report['total']}/{report['maximum']} in the recorded blind grade")
    actual = json.loads(subprocess.check_output([sys.executable, str(ROOT / "check.py")]))
    for name, value in actual.items():
        require(value == grades["expected"][name], f"Reference differs: {name}")
    capped = actual["adaptive_cap_5"]["expectation"]
    fixed = actual["fixed_cap_5"]["expectation"]
    saving = Fraction(fixed) - Fraction(capped)
    require(str(saving) == grades["expected"]["expected_cost_saving_at_cap_5"], "Saving differs")
    print(f"Adaptive {capped}, fixed {fixed}, saving {saving} under cap 5.")


if __name__ == "__main__":
    main()
