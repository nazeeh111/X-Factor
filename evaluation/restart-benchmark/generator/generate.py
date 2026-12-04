"""Create a private pair of unexposed interrupted calibration cases with public desks."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from prepare import read_packet


def generate(destination, cli, seeds_path):
    runtime = read_packet("cedar")
    destination.mkdir(parents=True, exist_ok=False)
    private = destination / "private"
    private.mkdir(mode=0o700)
    for name in ("draw.py", "gen.py", "acquire.py", "reference.py", "build_history.py", "watch.py", "grade.py"):
        shutil.copyfile(HERE / name, private / name)
    for name in ("BRIEF.md", "ADAPTER.md", "oracle.py", "checkpoint.py", "validate.py", "calibration.py"):
        (private / name).write_bytes(runtime[name])
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}

    def run(script, *args):
        subprocess.run([sys.executable, "-B", str(private / script), *map(str, args)],
                       env=environment, cwd=private, check=True)

    if seeds_path is None:
        run("draw.py")
    else:
        seeds = json.loads(seeds_path.read_text())
        if set(seeds) != {"cedar", "linden"} or any(type(n) is not int or not 0 <= n < 2**128 for n in seeds.values()):
            raise ValueError("expected a 128-bit integer seed for cedar and linden")
        (private / "seeds.json").write_bytes(seeds_path.read_bytes())
        sys.path.insert(0, str(private))
        from gen import make
        admissibility = {case: make(case, seeds[case]) for case in ("cedar", "linden")}
        (private / "admissibility.json").write_text(json.dumps(admissibility, indent=2) + "\n")
    (private / "seeds.json").chmod(0o600)
    run("acquire.py")
    run("build_history.py", "--destination", destination, "--xfactor", cli)
    admissibility = json.loads((private / "admissibility.json").read_text())
    for case, status in admissibility.items():
        if not status["unique"]:
            print(f"{case}: retained draw has no unique current optimum; omit it from timed comparisons.")
    print("Prepared packets/cedar and packets/linden. Give each worker a fresh copy of only its case.")
    print("Grant read access to its common evidence directory and keep private/ outside the worker environment.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new custodian directory")
    parser.add_argument("--xfactor", type=Path, default=HERE.parents[2] / "xfactor.py")
    parser.add_argument("--seeds", type=Path, help="replay a custodian's saved seeds.json")
    args = parser.parse_args()
    generate(args.destination.resolve(), args.xfactor.resolve(), args.seeds)
