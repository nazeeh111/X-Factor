"""Recompute the two open-problem endpoints, independently, from the sealed certificates."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from referee.verify import score_file

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "scientific-inputs"


def regrade():
    for line in (INPUTS / "SHA256SUMS").read_text().splitlines():
        checksum, name = line.split(maxsplit=1)
        if hashlib.sha256((INPUTS / name.strip()).read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Changed frozen scientific input: {name}")
    protocol = json.loads((ROOT / "protocol.json").read_text())
    ordered = [(c.lower(), a) for c, arms in protocol["order"].items() for a in arms]
    receipts = json.loads((ROOT / "timing.json").read_text())
    expected = json.loads((ROOT / "results.json").read_text())
    if [(r["case"], r["arm"]) for r in receipts] != ordered:
        raise ValueError("Unexpected author order")
    if [(r["case"], r["arm"]) for r in expected] != ordered:
        raise ValueError("Incomplete set of graded submissions")
    previous_end = 0
    values = {}
    for receipt, row in zip(receipts, expected):
        case, arm = row["case"], row["arm"]
        start, duration = receipt["start_unix"], receipt["closed_seconds"]
        if start < previous_end - 0.001 or not 0 <= duration <= protocol["wall_seconds"]:
            raise ValueError("Inconsistent or overlapping windows")
        previous_end = start + duration
        path = ROOT / "certificates" / f"{case}-{arm}.json"
        if receipt["certificate"] is None:
            if path.exists() or row["score"] is not None:
                raise ValueError("Missing certificate mismatch")
            values[(case, arm)] = None
            continue
        saved = receipt["certificate"]
        if saved["sha256"] != hashlib.sha256(path.read_bytes()).hexdigest() or not 0 <= saved["seconds"] <= duration + 0.001:
            raise ValueError("Submission differs from the deadline receipt")
        independent = score_file("case-" + case, path)
        common = subprocess.run([sys.executable, "-B", str(INPUTS / ("case-" + case) / "checker.py"), str(path)],
                                capture_output=True, text=True)
        agreed = json.loads(common.stdout)
        if agreed["valid"] != independent["valid"]:
            raise ValueError("Checkers disagree on validity")
        score = Fraction(independent["value"]) if independent["valid"] else None
        common_score = Fraction(agreed["score"]) if agreed["valid"] else None
        archived = Fraction(row["score"]) if row["score"] is not None else None
        if score != common_score or score != archived:
            raise ValueError("Checkers or archived results disagree")
        values[(case, arm)] = score
    return values


if __name__ == "__main__":
    for (case, arm), value in regrade().items():
        print(f"{case} {arm}: {value if value is not None else 'unscored'}")
