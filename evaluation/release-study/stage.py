"""Stage an isolated desk with only common materials and an assigned optional runtime."""

import argparse
import hashlib
import io
import json
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
FROZEN = "2d34193d9d70540f62b7eb9ede65931778337a31"
RUNTIME = [
    "research",
    "xfactor.py",
    "research_policy.py",
    "integrations",
    "CLI.md",
    "docs",
    ".agents/skills/x-factor",
    "catalog",
]


def deploy(engine, revision):
    with tarfile.open(
        fileobj=io.BytesIO(
            subprocess.check_output(
                ["git", "archive", revision, "--", *RUNTIME], cwd=ROOT
            )
        )
    ) as archive:
        # git archive contains only tracked project-owned paths.
        for member in archive.getmembers():
            if member.isreg():
                target = engine / member.name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(member).read())
                target.chmod(member.mode)


def digest_tree(engine):
    return {
        p.relative_to(engine).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(engine.rglob("*"))
        if p.is_file()
    }


def deploy_snapshot(engine):
    """For an exact historical comparison, require a full clone with the pinned runtime."""
    manifest = json.loads((BASE / "runtimes" / "candidate-freeze.json").read_text())
    index = json.loads((BASE.parent / "historical-runtimes.json").read_text())
    name = "evaluation/release-study/runtimes/candidate-delta.zip"
    delta = subprocess.check_output(["git", "show", index["revision"] + ":" + name], cwd=ROOT)
    if hashlib.sha256(delta).hexdigest() != manifest["delta_sha256"]:
        raise ValueError("Incorrect historical runtime delta")
    deploy(engine, manifest["base"])
    for name in manifest["removed"]:
        (engine / name).unlink()
    with zipfile.ZipFile(io.BytesIO(delta)) as zipped:
        for name in zipped.namelist():
            target = engine / name
            if (
                Path(name).is_absolute()
                or ".." in Path(name).parts
                or name not in manifest["sha256"]
            ):
                raise ValueError("Invalid delta path")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zipped.read(name))
    for name, mode in manifest["mode"].items():
        (engine / name).chmod(mode)
    if digest_tree(engine) != manifest["sha256"]:
        raise ValueError("Reconstructed runtime did not match the frozen candidate")
    return manifest["revision"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", choices=["A17", "K52", "J41", "V28", "R36", "M63"])
    args = parser.parse_args()
    desk = BASE / ".work" / args.label
    desk.parent.mkdir(exist_ok=True)
    shutil.copytree(BASE / "common", desk)
    if args.label in ("J41", "V28", "R36", "M63"):
        if args.label in ("J41", "V28"):
            rev = FROZEN
            deploy(desk / "engine", rev)
        else:
            rev = deploy_snapshot(desk / "engine")
        (desk / ".runtime.json").write_text(
            json.dumps(
                {"revision": rev, "sha256": digest_tree(desk / "engine")}, indent=2
            )
            + "\n"
        )
    print(desk)


if __name__ == "__main__":
    main()
