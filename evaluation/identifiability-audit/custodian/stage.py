"""Prepare single-use investigator desks and release the second record after sealing."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE.parents[1]
REV = "21c403690ded79df4d5db6db8cf6526c9ed34748"

RUNTIME_DIGEST = "a7172b85e69a4eecd948cf5ef86df0bfbfb6142ac74924320438687220fcff34"
PATHS = ["research", "xfactor.py", "research_policy.py", ".agents/skills/x-factor", "catalog",
         "integrations", "CLI.md", "docs"]


def check_snapshot(root):
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != RUNTIME_DIGEST:
        raise ValueError("Runtime source differs from the frozen investigator runtime")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("stage", "release"))
    parser.add_argument("desk", type=Path)
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--engine-source", type=Path, help="Unpacked source tree matching the frozen native runtime")
    args = parser.parse_args()
    desk = args.desk.resolve()
    if args.action == "stage":
        desk.mkdir(parents=True)
        for source in (BASE / "common").iterdir():
            if source.is_file():
                shutil.copy2(source, desk)
        if args.native:
            engine = desk / "engine"
            engine.mkdir()
            if args.engine_source:
                for name in PATHS:
                    source = args.engine_source / name
                    target = engine / name
                    if source.is_dir():
                        shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                    else:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(source, target)
            else:
                archive = subprocess.check_output(["git", "-C", str(ROOT), "archive", REV, *PATHS])
                subprocess.run(["tar", "-xf", "-", "-C", str(engine)], input=archive, check=True)
            check_snapshot(engine)
    else:
        deadline = time.monotonic() + 1800
        while not (desk / "seals/initial/receipt.json").is_file():
            if time.monotonic() >= deadline:
                raise SystemExit("No initial seal")
            time.sleep(.25)
        shutil.copyfile(HERE / "SERVICE.md", desk / "SERVICE.md")
