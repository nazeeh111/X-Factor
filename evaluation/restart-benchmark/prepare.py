"""Provision a pair of identical research desks from a frozen calibration episode."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ARCHIVE_SHA256 = "860be5189ae5a45634f07c0c9a2208a0bd43214a1a8f76e9ff960c44451a7fcd"
CASES = {"alder": "original", "birch": "original", "cedar": "confirmation", "linden": "confirmation"}


def digest(content):
    return hashlib.sha256(content).hexdigest()


def read_packet(case):
    archive = HERE / "packets.zip"
    if digest(archive.read_bytes()) != ARCHIVE_SHA256:
        raise ValueError("packet archive hash mismatch")
    prefix = f"{CASES[case]}/{case}/"
    with ZipFile(archive) as source:
        manifest = source.read(prefix + "SHA256SUMS").decode()
        files = {}
        for line in manifest.splitlines():
            expected, name = line.split("  ", 1)
            member = PurePosixPath(name)
            if member.is_absolute() or ".." in member.parts or name in files:
                raise ValueError(f"invalid manifest member {name!r}")
            content = source.read(prefix + name)
            if digest(content) != expected:
                raise ValueError(f"digest mismatch for {name}")
            files[name] = content
        return files


def invoke(cli, *args, response=None):
    proc = subprocess.run(
        [sys.executable, "-B", str(cli), *map(str, args)],
        input=json.dumps(response) if response is not None else None,
        text=True, check=True, capture_output=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return json.loads(proc.stdout)


def prepare(case, destination, cli):
    files = read_packet(case)
    old = json.loads(files.pop("native/state.json"))
    if files.pop("native/.lock") != b"":
        raise ValueError("unexpected historical lock contents")
    destination.mkdir(parents=True, exist_ok=False)
    common = destination / "common"
    direct = destination / "direct"
    native = direct / "native"
    common.mkdir()
    direct.mkdir()
    for name, content in files.items():
        (direct / name).write_bytes(content)
        (common / name).write_bytes(content)
    (common / "campaign.json").write_bytes(files["previous.json"])
    invoke(cli, "start", "--config", common / "config.json", "--goal-file", common / "GOAL.txt",
           "--run", native, "--steps", old["steps"], "--learning", old["learning"])
    for event in old["history"]:
        request = invoke(cli, "next", native)
        response = {**event["response"], "request_id": request["request_id"]}
        invoke(cli, "submit", native, "-", response=response)
    fresh = json.loads((native / "state.json").read_text())
    if fresh["status"] != old["status"] or fresh["cwd"] != str(common):
        raise ValueError("native episode failed to resume at the new location")
    if [row["check"] for row in fresh["history"]] != [row["check"] for row in old["history"]]:
        raise ValueError("historical verifier receipts differ from the frozen episode")
    (common / "campaign.json").write_bytes(files["campaign.json"])
    for item in common.iterdir():
        item.chmod(0o444)
    common.chmod(0o555)
    sums = "".join(
        f"{digest(item.read_bytes())}  {item.relative_to(direct).as_posix()}\n"
        for item in sorted(direct.rglob("*")) if item.is_file()
    )
    (direct / "SHA256SUMS").write_text(sums)
    shutil.copytree(direct, destination / "xfactor")
    return {"case": case, "desks": ["direct", "xfactor"], "verified_profiles": len(fresh["history"]),
            "desk_manifest_sha256": digest(sums.encode())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("destination", type=Path, help="new directory for both desks and shared evidence")
    parser.add_argument("--xfactor", type=Path, default=HERE.parents[1] / "xfactor.py",
                        help="X Factor CLI for reconstructing historical verifier receipts")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.case, args.destination.resolve(), args.xfactor.resolve()), indent=2))
    except subprocess.CalledProcessError as exc:
        sys.exit(f"Historical CLI failed: {exc.stderr.strip() or exc.stdout.strip()}")
    except (OSError, KeyError, ValueError) as exc:
        sys.exit(f"Preparation failed: {exc}")


if __name__ == "__main__":
    main()
