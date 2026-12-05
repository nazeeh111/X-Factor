"""Replay the sealed comparison using standard-library Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from custodian.judge import grades, reference

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "records"
WALL, CPU = 480, 60


def read(path):
    return json.loads(path.read_text())


def check_receipt(folder):
    receipt = read(folder / "receipt.json")
    for name, expected in receipt["sha256"].items():
        if name not in {"initial.json", "final.json", "report.md", "solve.py"}:
            raise ValueError("Unexpected seal artifact")
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Seal digest changed: {folder.name}/{name}")
    return receipt


def arm(label, execute):
    desk = RECORDS / label
    delivery = read(desk / "delivery.json")
    if delivery["brief_sha256"] != hashlib.sha256((HERE / "common/BRIEF.md").read_bytes()).hexdigest():
        raise ValueError("Brief differs from delivered bytes")
    if delivery.get("service_released_utc"):
        if delivery["service_sha256"] != hashlib.sha256((HERE / "custodian/SERVICE.md").read_bytes()).hexdigest():
            raise ValueError("Service record differs from delivered bytes")
        if delivery["service_released_utc"] < delivery["initial_seal_utc"]:
            raise ValueError("Service release precedes commissioning seal")
        if "final_seal_utc" in delivery and delivery["final_seal_utc"] < delivery["service_released_utc"]:
            raise ValueError("Final seal precedes service release")
    if label == "native":
        trace = read(desk / "native-trace.json")
        if trace["objective_sha256"] != delivery["brief_sha256"] or not trace["history"]:
            raise ValueError("Native history missing or for a different brief")
    inputs = {}
    timings = {}
    for stage in ("initial", "final"):
        folder = desk / stage
        if not folder.exists():
            inputs[stage] = {}
            timings[stage] = None
            continue
        receipt = check_receipt(folder)
        timings[stage] = {key: receipt[key] for key in ("elapsed_s", "child_cpu_s")}
        if receipt["elapsed_s"] > WALL or receipt["child_cpu_s"] >= CPU:
            inputs[stage] = {}
        else:
            inputs[stage] = read(folder / (stage + ".json"))
    scored = grades(inputs["initial"], inputs["final"])
    reproduced = None
    if execute and (desk / "final/solve.py").is_file():
        with tempfile.TemporaryDirectory() as temp:
            fresh = Path(temp)
            for path in [HERE / "common/BRIEF.md", HERE / "custodian/SERVICE.md", desk / "final/solve.py"]:
                shutil.copy2(path, fresh)
            subprocess.run([sys.executable, "-B", "solve.py"], cwd=fresh, check=True,
                           timeout=60, stdout=subprocess.DEVNULL)
            reproduced = all((fresh / (stage + ".json")).read_bytes() ==
                             (desk / stage / (stage + ".json")).read_bytes() for stage in ("initial", "final"))
    verifier_controls = None
    if execute and (desk / "check.py").exists():
        def verdict(certificate):
            submission = json.dumps({"response": {"certificate": certificate}})
            with tempfile.TemporaryDirectory() as temp:
                files = [HERE / "common/BRIEF.md", HERE / "custodian/SERVICE.md", desk / "check.py",
                         desk / "initial/initial.json", desk / "final/final.json", desk / "final/solve.py",
                         desk / "final/report.md"]
                for source in files:
                    shutil.copy2(source, temp)
                proc = subprocess.run([sys.executable, "-B", "check.py"], input=submission, cwd=temp,
                                      capture_output=True, text=True, check=True, timeout=60)
            return json.loads(proc.stdout)["status"]
        false_certificate = json.loads(json.dumps(inputs))
        false_certificate["final"]["full_pairs"] = []
        verifier_controls = {"sealed": verdict(inputs), "false_unique": verdict(false_certificate)}
    return {"native_checker_controls": verifier_controls, "component_scores": scored, "score": sum(scored.values()), "timing": timings,
            "solver_reproduces_seals": reproduced}


def controls():
    # The post-amendment worlds alone cannot answer the full-spectrum ambiguity question.
    a, b = json.loads(json.dumps(reference()))
    if not all(grades(a, b).values()):
        raise ValueError("Judge rejected the oracle")
    b["full_pairs"] = []
    wrong = grades(a, b)
    if sum(wrong.values()) != 6 or wrong["full_pairs"]:
        raise ValueError("Judge accepted false complete identifiability")
    b["site17"] = "always"
    if grades(a, b)["site17"]:
        raise ValueError("Judge accepted overconfident site occupancy")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scores-only", action="store_true", help="Skip execution of archived investigator code")
    options = parser.parse_args()
    for name, digest in read(HERE / "preregistration.json")["files"].items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Preregistered material changed: " + name)
    controls()
    result = {label: arm(label, not options.scores_only) for label in ("direct", "native")}
    print(json.dumps(result, indent=2))
    expected = read(HERE / "results.json")
    if options.scores_only:
        for row in expected.values():
            row["solver_reproduces_seals"] = None
            row["native_checker_controls"] = None
    if result != expected:
        raise SystemExit("Replay differs from the published outcome")
