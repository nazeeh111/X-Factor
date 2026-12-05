"""Stage a single participant desk and carry forward its final eligible snapshot."""

import argparse
import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = "7e4096b8b9e83af2111d60ebf9d985f1ac86506a"
ARMS = {"S24": "candidate", "B79": "frozen", "U65": "direct"}
spec = importlib.util.spec_from_file_location("runtime_stager", HERE.parent / "release-study/stage.py")
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


def seals(desk):
    root = desk / "receipts"
    completed = (p.parent for p in root.glob("*/receipt.json"))
    return sorted(completed, key=lambda p: int(p.name))


def manifest(candidate):
    output = HERE / "assignment.json"
    state = dict(frozen=FROZEN, candidate=candidate, arms=ARMS)
    if output.exists():
        if json.loads(output.read_text()) != state:
            raise ValueError("Existing assignment pins different revisions")
    else:
        output.write_text(json.dumps(state, indent=2) + "\n")


def stage(label, phase):
    assignment = json.loads((HERE / "assignment.json").read_text())
    arm = assignment["arms"][label]
    revision = assignment.get(arm)
    area = HERE / ".work" / label
    desk = area / str(phase)
    shutil.copytree(HERE / "common", desk)
    if revision:
        runtime.deploy(desk / "engine", revision)
        hashes = runtime.digest_tree(desk / "engine")
        stamp = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
        (desk / ".runtime.json").write_text(json.dumps(dict(revision=revision, sha256=stamp)) + "\n")
    if phase == 2:
        shutil.copy2(HERE / "BULLETIN.md", desk)
        snapshots = seals(area / "1")
        moved = []
        if snapshots:
            for file in snapshots[-1].iterdir():
                if file.name == "receipt.json":
                    continue
                target = desk / file.name
                if file.is_dir():
                    shutil.copytree(file, target)
                else:
                    shutil.copy2(file, target)
            old, new = str(area / "1").encode(), str(desk).encode()
            for path in (desk / "run").rglob("*"):
                if path.is_file() and not path.is_symlink():
                    data = path.read_bytes()
                    if old in data:
                        path.write_bytes(data.replace(old, new))
                        moved.append(path.relative_to(desk).as_posix())
        (desk / ".handoff.json").write_text(json.dumps(dict(
            seal=snapshots[-1].name if snapshots else None, relocated=sorted(moved),
        )) + "\n")
    print(desk)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("label", choices=ARMS)
    cli.add_argument("phase", type=int, choices=(1, 2))
    cli.add_argument("--candidate", help="Pin the candidate revision before first dispatch")
    args = cli.parse_args()
    if args.candidate:
        manifest(args.candidate)
    stage(args.label, args.phase)
