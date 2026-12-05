"""Make a content identity for the pinned frontier engine and inspect staged desks."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from stage import CANDIDATE, HERE, runtime


def identity(files):
    encoded = json.dumps(files, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def check():
    with tempfile.TemporaryDirectory() as temp:
        exported = Path(temp)
        runtime.deploy(exported, CANDIDATE)
        files = runtime.digest_tree(exported)
    staged = {}
    for label in ["P86", "V41", "N74"]:
        root = HERE / ".work" / label / "engine"
        current = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in files}
        digest = identity(current)
        assert digest == identity(files), label
        staged[label] = digest
    return dict(revision=CANDIDATE, files=len(files), manifest_sha256=identity(files), staged=staged)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    value = check()
    payload = json.dumps(value, indent=2) + "\n"
    if args.write:
        (HERE / "runtime-identity.json").write_text(payload)
    else:
        assert json.loads((HERE / "runtime-identity.json").read_text()) == value
