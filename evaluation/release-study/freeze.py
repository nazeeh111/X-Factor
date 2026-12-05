"""Freeze the active native skill/runtime bytes as a portable delta against base."""

import hashlib
import json
import os
import subprocess
import zipfile

from stage import BASE, FROZEN, ROOT, RUNTIME


def tracked(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().splitlines()


def main():
    out = BASE / "runtimes"
    out.mkdir(exist_ok=True)
    names = RUNTIME + ["study"]
    base = set(tracked("ls-tree", "-r", "--name-only", FROZEN, "--", *names))
    current = set(tracked("ls-files", "--", *names)) | set(
        tracked("ls-files", "--others", "--exclude-standard", "--", *names)
    )
    current = {n for n in current if (ROOT / n).is_file()}
    payload = {p: (ROOT / p).read_bytes() for p in sorted(current)}
    modes = {p: (0o755 if os.access(ROOT / p, os.X_OK) else 0o644) for p in payload}
    hashes = {p: hashlib.sha256(b).hexdigest() for p, b in payload.items()}
    tag = (
        "candidate-"
        + hashlib.sha256(
            json.dumps([hashes, modes], sort_keys=True).encode()
        ).hexdigest()[:16]
    )
    path = out / "candidate-delta.zip"
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for p, b in payload.items():
            if (
                p not in base
                or subprocess.check_output(["git", "show", f"{FROZEN}:{p}"], cwd=ROOT)
                != b
            ):
                z.writestr(p, b)
    manifest = {
        "revision": tag,
        "base": FROZEN,
        "sha256": hashes,
        "mode": modes,
        "removed": sorted(base - current),
        "delta_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    target = out / "candidate-freeze.json"
    with target.open("x") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    if any((ROOT / p).read_bytes() != b for p, b in payload.items()):
        raise SystemExit("Candidate changed during freeze")
    print(tag, manifest["delta_sha256"])


if __name__ == "__main__":
    main()
