"""Replay the exact reference, archive grades and retained scientific sources."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

import oracle
from collect import grade_archive, verify_publication
from stage import HERE, runtime

PHASE_ONE = {
    "B79": ("solve.py", "checks.py"),
    "S24": ("audit.py", "audit_check.py"),
    "U65": ("solve.py", "audit.py"),
}


PHASE_TWO = {"B79": ("revise.py",), "U65": ("ticket.py",), "S24": ("revised.py", "revised_check.py")}


def run(desk, *command):
    return subprocess.run([sys.executable, "-B", *command], cwd=desk, check=True,
                          text=True, stdout=subprocess.PIPE)


def replay_record(label, phase, commands, controls):
    source = HERE / "records" / label / str(phase)
    with tempfile.TemporaryDirectory(prefix="xfactor-trial-") as temp:
        desk = Path(temp)
        shutil.copytree(HERE / "common", desk, dirs_exist_ok=True)
        shutil.copytree(source, desk, dirs_exist_ok=True)
        if phase == 2:
            shutil.copy2(HERE / "BULLETIN.md", desk)
        (desk / "answer.json").unlink()
        for command in commands:
            run(desk, *command.split())
        grade = oracle.grade(oracle.load(desk / "answer.json"), phase)
        assert grade == oracle.grade(oracle.load(source / "answer.json"), phase), (label, phase, grade)
        if controls and label == "S24":
            engine = desk / "engine"
            stamp = oracle.load(source / "runtime.json")
            assert stamp["revision"] == oracle.load(HERE / "assignment.json")["candidate"]
            with ZipFile(HERE / "candidate-runtime.zip") as archive:
                archive.extractall(engine)
            hashes = runtime.digest_tree(engine)
            assert hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() == stamp["sha256"]
            prefix = "audit" if phase == 1 else "revised"
            goal = "BRIEF.md" if phase == 1 else "REVISED-BRIEF.md"
            check = run(desk, "engine/integrations/check_controls.py", "--config", f"{prefix}-config.json",
                        "--goal-file", goal, "--controls", f"{prefix}-controls.json")
            result = json.loads(check.stdout)
            assert result["passed"], result
        print(f"{label}/{phase}: retained computation reproduces archive")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--native-controls", action="store_true")
    args = cli.parse_args()
    verify_publication()
    run(HERE, "replay_early.py")
    run(HERE, "crosscheck.py")
    grades = grade_archive()
    assert json.loads(json.dumps(grades)) == oracle.load(HERE / "grades.json")
    for label, commands in PHASE_ONE.items():
        replay_record(label, 1, commands, args.native_controls)
    for label, commands in PHASE_TWO.items():
        replay_record(label, 2, commands, args.native_controls)
