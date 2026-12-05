"""Stage a matched clean-adapter desk or smoke-test the ordinary launcher."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from stage import CANDIDATE, runtime


def stage(desk, candidate):
    shutil.copytree(ROOT / "common", desk, dirs_exist_ok=True)
    shutil.copytree(ROOT / "instances/C", desk, dirs_exist_ok=True)
    for name in ("native_check.py", "config.json"):
        shutil.copy2(HERE / name, desk)
    if candidate:
        runtime.deploy(desk / "engine", CANDIDATE)


def smoke(desk):
    def run(args, response=None):
        result = subprocess.run(args, input=response, cwd=desk, text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr.replace(str(desk), "<desk>") or result.stdout.replace(str(desk), "<desk>"))
        return result.stdout

    exact = int(run(["python3", "check.py", "incumbent.json"]))
    packet = json.loads(run(["./engine/research", "--native", "--goal-file", "BRIEF.md",
                             "--config", "config.json", "--learning", "off", "--involvement",
                             "autonomous", "--steps", "3", "--run", "run"]))
    certificate = json.loads((desk / "incumbent.json").read_text())
    coverage = dict(status="unavailable", detail="Synthetic local fixture supplied all evidence.")
    intake = dict(phase="intake", scope="Fixture only", sources=[],
                  coverage={area: coverage for area in ("literature", "status", "overlap")})
    verify = json.loads(run(["python3", "engine/xfactor.py", "submit", "run", "-"], json.dumps(dict(
        request_id=packet["request_id"], strategy="Validate the supplied incumbent",
        claim=f"Feasible spacing {exact}", certificate=certificate, research_check=intake,
    ))))
    check = verify.get("check", verify)
    assert check["status"] == "verified", sorted(verify)
    assert check["verified_claim"] == f"A feasible layout attains squared separation {exact}."
    invalid = dict(certificate, score=exact+1)
    rejected = json.loads(run(["python3", "native_check.py"],
                              json.dumps({"response": {"certificate": invalid}})))
    assert rejected["status"] == "unresolved"
    print(f"Exact calculator and ordinary native submission both verify {exact}; altered score rejected.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("desk", choices=("R15", "N74", "smoke"))
    args = cli.parse_args()
    if args.desk == "smoke":
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            stage(work, True)
            smoke(work)
    else:
        desk = ROOT / ".work" / args.desk
        desk.mkdir()
        stage(desk, args.desk == "N74")
        print(desk)
