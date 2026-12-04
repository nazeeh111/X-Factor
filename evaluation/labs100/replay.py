"""Verify frozen inputs and all length-100 research submissions with two checkers."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from independent import evaluate, read_certificate

ROOT = Path(__file__).resolve().parent
CASE = ROOT / "case"
ARMS = ("x-factor", "stack-plus-01", "direct", "x-factor-supplement")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    hashes = json.loads((CASE / "SHA256SUMS.json").read_text())
    for name, expected in hashes.items():
        if digest(CASE / name) != expected:
            raise ValueError(f"Changed frozen case file: {name}")
    reference = read_certificate(CASE / "baseline.json")
    if evaluate(CASE / "baseline.json")["energy"] != 578:
        raise ValueError("The published reference failed independent verification")
    records = json.loads((ROOT / "results.json").read_text())
    if tuple(row["arm"] for row in records["submissions"]) != ARMS:
        raise ValueError("Arm order differs from the frozen protocol")
    output = []
    last_stop = 0
    for row in records["submissions"]:
        arm = row["arm"]
        if row["start_unix"] < last_stop:
            raise ValueError("Author windows overlap")
        last_stop = row["start_unix"] + 240
        if row["certificate_sha256"] is None:
            if row["energy"] is not None or (ROOT / "certificates" / (arm + ".json")).exists():
                raise ValueError(f"{arm}: inconsistent missing submission")
            output.append({"arm": arm, "energy": None})
            continue
        path = ROOT / "certificates" / (arm + ".json")
        if digest(path) != row["certificate_sha256"] or not 0 <= row["written_seconds"] <= 240:
            raise ValueError(f"{arm}: inconsistent receipt")
        independent = evaluate(path, reference)
        common = subprocess.run([sys.executable, "-B", str(CASE / "checker.py"), str(path)],
                                capture_output=True, text=True)
        result = json.loads(common.stdout)
        if result["valid"] != independent["valid"]:
            raise ValueError(f"{arm}: independent checker disagreement")
        if not result["valid"]:
            if row["energy"] is not None:
                raise ValueError(f"{arm}: invalid submission recorded with a score")
            output.append({"arm": arm, "energy": None})
            continue
        for key in ("energy", "correlations", "supplied_reference_orbit", "merit_factor_exact",
                    "strict_reference_improvement", "record_gain", "optimality_proven"):
            if result[key] != independent[key]:
                raise ValueError(f"{arm}: checkers disagree on {key}")
        if independent["energy"] != row["energy"] or independent["supplied_reference_orbit"] != row["reference_orbit"]:
            raise ValueError(f"{arm}: recorded score differs from the submitted sequence")
        output.append({"arm": arm, "energy": result["energy"], "record_gain": result["record_gain"]})
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
