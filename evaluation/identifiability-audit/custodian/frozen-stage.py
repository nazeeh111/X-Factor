"""Prepare single-use investigator desks and release the second record after sealing."""
import argparse
from pathlib import Path
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE.parents[1]
REV = "21c403690ded79df4d5db6db8cf6526c9ed34748"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("stage", "release"))
    parser.add_argument("desk", type=Path)
    parser.add_argument("--native", action="store_true")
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
            paths = ["research", "xfactor.py", "research_policy.py", ".agents/skills/x-factor", "catalog",
                     "integrations", "CLI.md", "docs"]
            archive = subprocess.check_output(["git", "-C", str(ROOT), "archive", REV, *paths])
            subprocess.run(["tar", "-xf", "-", "-C", str(engine)], input=archive, check=True)
    else:
        deadline = time.monotonic() + 1800
        while not (desk / "seals/initial/receipt.json").is_file():
            if time.monotonic() >= deadline:
                raise SystemExit("No initial seal")
            time.sleep(.25)
        shutil.copyfile(HERE / "SERVICE.md", desk / "SERVICE.md")
