"""Stage one masked desktop and optionally deploy the pinned runtime."""

import argparse
import importlib.util
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATE = "b53967af68af66286e9d05028a4ff47c1550ae84"
DESKS = {
    "K12": ("A", "direct"), "P86": ("A", "candidate"),
    "V41": ("B", "candidate"), "Q57": ("B", "direct"),
}
spec = importlib.util.spec_from_file_location("runtime", HERE.parent / "release-study/stage.py")
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


def stage(label):
    instance, arm = DESKS[label]
    desk = HERE / ".work" / label
    shutil.copytree(HERE / "common", desk)
    shutil.copytree(HERE / "instances" / instance, desk, dirs_exist_ok=True)
    if arm == "candidate":
        runtime.deploy(desk / "engine", CANDIDATE)
    print(desk)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("label", choices=DESKS)
    stage(cli.parse_args().label)
