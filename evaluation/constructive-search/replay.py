"""Recheck the held-out scientific scores, sealed windows and two-case success criterion."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from grade_blind import load_instances, score_file

ROOT = Path(__file__).resolve().parent


def replay():
    study = json.loads((ROOT / "results.json").read_bytes())
    archive = ROOT / "inputs.zip"
    if sha256(archive.read_bytes()).hexdigest() != study["input_archive_sha256"]:
        raise ValueError("Scientific archive changed")
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        with ZipFile(archive) as data:
            data.extractall(folder)
        instances = load_instances(folder)
        commitment = json.loads((folder / "COMMITMENT.json").read_bytes())
        for name, expected in commitment["referee"]["entries"].items():
            if sha256((folder / "referee" / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Referee differs in {name}")
        last_close = 0
        observed = {}
        for row in study["runs"]:
            case, arm = row["case"], row["workflow"]
            if (case, arm) in observed:
                raise ValueError("Duplicate workflow for this case")
            t = row["timing"]
            if not 0 < t["closed_seconds"] <= t["limit_seconds"] == 180 or t["start_utc"] < last_close:
                raise ValueError("Timing differs from the serial, equal-budget design")
            last_close = t["start_utc"] + t["closed_seconds"]
            cert = ROOT / "certificates" / f"{case}-{arm}.json"
            saved = t["certificate"]
            if saved and (not 0 <= saved["seconds"] <= t["closed_seconds"] + 0.001
                          or sha256(cert.read_bytes()).hexdigest() != saved["sha256"]):
                raise ValueError("Final certificate differs from the sealed bytes")
            if not saved and cert.exists():
                raise ValueError("Unsealed final certificate")
            checked = score_file(case, instances[case], cert if saved else None)
            if checked != row["assessment"]:
                raise ValueError("Blind score disagrees with published result")
            second = json.loads(subprocess.check_output(
                [sys.executable, "-B", str(folder / "referee/grade.py"), case, str(cert)], text=True))
            if second["valid"] != (checked["status"] == "valid") or second["score"] != checked.get("objective"):
                raise ValueError("Independent computations disagree")
            start = score_file(case, instances[case], folder / case / "baseline.json")
            if start["objective"] != row["baseline"]:
                raise ValueError("Starting score differs")
            observed[case, arm] = checked.get("objective")
        strict_wins = 0
        for case in ("case-a", "case-b"):
            direct = observed[case, "direct"]
            candidate = observed[case, "xfactor"]
            if direct is not None and candidate is not None:
                strict_wins += (candidate > direct if case == "case-a" else candidate < direct)
        if len(observed) != 4 or (strict_wins == 2) != study["both_strict_wins"]:
            raise ValueError("Paired conclusion differs")
        followup = study["open_followup"]
        timing = followup["timing"]
        if timing["start_utc"] < last_close or not 0 < timing["closed_seconds"] <= timing["limit_seconds"] == 240:
            raise ValueError("Open follow-up window differs")
        path = ROOT / "certificates/case-b-open.json"
        saved = timing["certificate"]
        checked = score_file("case-b", instances["case-b"], path if saved else None)
        if (checked != followup["assessment"] or (saved and (saved["sha256"] != checked["sha256"]
                or not 0 <= saved["seconds"] <= timing["closed_seconds"] + 0.001))):
            raise ValueError("Open follow-up differs from its sealed receipt")
        second = json.loads(subprocess.check_output(
            [sys.executable, "-B", str(folder / "referee/grade.py"), "case-b", str(path)], text=True))
        if second["score"] != checked.get("objective"):
            raise ValueError("Independent follow-up scores disagree")
        proof = ROOT / "network-proof"
        verified = subprocess.check_output([sys.executable, "-I", "-B", str(proof / "verify.py"),
            str(folder / "case-b/instance.json"), str(proof / "diagonal-certificate.json")], text=True)
        lower = followup["post_study_lower_bound"]
        if not verified.rstrip().endswith(f"robust optimum >= {lower}") or lower > checked["objective"]:
            raise ValueError("Post-study proof and feasible interval disagree")
        changed = json.loads((proof / "diagonal-certificate.json").read_bytes())
        changed["cuts"][20]["b"] += 1
        altered_path = folder / "altered.json"
        altered_path.write_text(json.dumps(changed))
        negative = subprocess.run([sys.executable, "-I", "-B", str(proof / "verify.py"),
            str(folder / "case-b/instance.json"), str(altered_path)], capture_output=True, text=True)
        if negative.returncode != 1 or "rejected prefix 21" not in negative.stdout + negative.stderr:
            raise ValueError("An invalid prefix bound was not correctly rejected")
        return observed


if __name__ == "__main__":
    for (case, method), value in replay().items():
        print(case, method, value)
