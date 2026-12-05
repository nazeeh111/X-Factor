"""Assemble the paper from the repository's current source, checker and licensed inputs."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="A new delivery directory")
    args = parser.parse_args()
    includes = ["figure.py", "reproduce.py", "README.md", "release-field/reference.py"]
    includes.extend("release-field/extension/" + name for name in ("replay.py", "check.cpp", "branches.json"))
    includes.extend("field-research/ta32/" + name for name in
                    ("ta32.txt", "witness.json", "verify.py", "DATA-LICENSE.txt"))
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        for name in ["main.tex", "floors.pdf", *includes]:
            source = (EVALUATION if "/" in name else HERE) / name
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
        subprocess.run([sys.executable, "-B", "-S", stage / "reproduce.py", "--extended"], check=True)
        flags = [arg for name in includes for arg in ("--include", name)]
        subprocess.run([sys.executable, EVALUATION.parent / "integrations" / "paper.py",
                        stage / "main.tex", "--out", args.out.resolve(), *flags], check=True)


if __name__ == "__main__":
    main()
