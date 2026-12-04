"""After the matched trial, replay its actual rational witnesses through successive native requests."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ADAPTER = """import json, sys
from pathlib import Path
from checker import evaluate

packet = json.load(sys.stdin)
if packet["objective"] != Path("objective.txt").read_text():
    raise ValueError("objective differs")
result = evaluate({"certificate": packet["response"]["certificate"]})
metric = {"name": result["metric"], "scope": result["scope"], "direction": "min",
          "value": {"numerator": result["score_numerator"], "denominator": result["score_denominator"]}}
print(json.dumps({"status":"partial", "verified_claim":result["verified_claim"],
                  "detail":"Calculated the exact convolution.", "progress_metric":metric}))
"""


def replay(engine):
    with tempfile.TemporaryDirectory() as workspace:
        desk = Path(workspace)
        for name in ("checker.py", "objective.txt"):
            shutil.copyfile(ROOT / "scientific-inputs/case-a" / name, desk / name)
        (desk / "adapter.py").write_text(ADAPTER)
        (desk / "config.json").write_text(json.dumps({
            "verifier": [sys.executable, "-B", "adapter.py"], "verifier_scope": "claim",
            "evidence_files": ["adapter.py", "checker.py", "objective.txt"], "memory": False,
        }))

        def cli(*args, payload=None):
            return json.loads(subprocess.check_output([sys.executable, "-B", str(engine), *args], cwd=desk,
                              input=json.dumps(payload) if payload is not None else None, text=True))
        cli("start", "--goal-file", "objective.txt", "--run", "run", "--config", "config.json", "--steps", "12")
        certificates = {}
        for name in ("direct", "released", "candidate"):
            document = json.loads((ROOT / "certificates" / f"a-{name}.json").read_text())
            certificates[name] = document.get("certificate", document)
        order = ("released", "direct", "candidate", "released", "candidate", "released", "candidate", "released")
        for name in order:
            packet = cli("next", "run")
            cli("submit", "run", "-", payload={"request_id": packet["request_id"],
                "strategy": "Evaluate a stored witness.", "claim": "A feasible 37-bin bound.",
                "certificate": certificates[name]})
        current = cli("next", "run").get("checked_progress")
        same = None
        if current is not None:
            state = desk / "run/state.json"
            before = state.read_bytes()
            receipt = cli("status", "run", "--attempt", str(current["best"]["attempt"]))
            same = (before == state.read_bytes() and receipt["certificate"] == certificates["direct"]
                    and receipt["evidence_status"] == "current")
        with (desk / "objective.txt").open("a") as changed:
            changed.write("\n")
        return {"submitted": len(order), "best": current["best"] if current else None,
                "receipt_matches_best_without_changing_run": same,
                "comparison_after_input_change": cli("next", "run").get("checked_progress")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, default=ROOT.parents[1] / "xfactor.py")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = replay(args.engine.resolve())
    print(json.dumps(result, indent=2))
    if args.check and (not result["best"] or result["best"]["attempt"] != 2
                       or result["receipt_matches_best_without_changing_run"] is not True
                       or result["comparison_after_input_change"] is not None):
        raise SystemExit("The registered incumbent, its receipt, or its withdrawal differs.")
