"""Validate the sealed five-dimensional witnesses and their independently adjudicated scope."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    audit = json.loads((ROOT / "adjudication.json").read_text())
    study = json.loads((ROOT / "runs.json").read_text())
    if len(study) != 4 or len({row["arm"] for row in study}) != 4:
        raise ValueError("expected four independent arms")
    if digest(ROOT / "packet/SHA256SUMS") != audit["case_manifest_sha256"]:
        raise ValueError("case manifest changed")
    for line in (ROOT / "packet/SHA256SUMS").read_text().splitlines():
        hash_value, name = line.split(maxsplit=1)
        if digest(ROOT / "packet" / name) != hash_value:
            raise ValueError(f"input changed: {name}")
    for row in study:
        desk = ROOT / "runs" / row["desk"]
        receipt = desk / "receipt.json"
        meta = json.loads(receipt.read_text())
        verdict = audit["rows"][row["opaque_id"]]
        key = meta["last"]
        submitted = desk / (key + ".json")
        if (digest(receipt) != row["receipt_sha256"] or digest(submitted) != key or
                key != verdict["final_sha256"] or key != row["final"] or
                not any(s["sha256"] == key and 0 <= s["seconds"] <= 240 for s in meta["submissions"])):
            raise ValueError("final witness and scientific review disagree")
        omitted = row.get("omitted_executables", {})
        for name, expected in meta["artifacts"].items():
            source = omitted.get(name)
            if source:
                if source not in meta["artifacts"] or not (desk / source).is_file():
                    raise ValueError("omitted executable is missing its sealed source")
            elif digest(desk / name) != expected:
                raise ValueError("scientific attachment differs from its sealed digest")
        if "closure" in meta:
            observer = json.loads((desk / "observer.json").read_text())
            if key not in observer["snapshots_observed"] or observer["stopped_at"] < meta["start_utc_unix"] + 240:
                raise ValueError("independent observer did not retain the reported final")
        result = json.loads(subprocess.check_output(
            [sys.executable, "-B", str(ROOT / "packet/check.py"), str(submitted)]))
        if not result["valid"] or result["points"] != verdict["lower_witness_points"]:
            raise ValueError("exact lower witness disagrees with review")
        print(row["arm"], result["points"], "verified points; reviewed unrestricted interval", verdict["unrestricted_interval"])


if __name__ == "__main__":
    verify()
