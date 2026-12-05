"""Bound study time and seal exact checked witnesses."""
import argparse
import hashlib
import json
import time
from pathlib import Path

from check import read, score

DEADLINE = 240
ALLOWED = {".py", ".cpp", ".cc", ".c", ".h", ".json", ".jsonl", ".md", ".txt", ".rs", ".sh", ".jl", ".R"}
COMMON = {"instance.json", "incumbent.json", "clock.py", "meter.py", "check.py", "BRIEF.md", "config.json"}


def elapsed(root):
    return time.monotonic() - read(root / ".clock.json")["monotonic"]


def seal(root):
    if elapsed(root) > DEADLINE:
        raise SystemExit("Deadline passed")
    answer = root / "answer.json"
    obtained = score(read(root / "instance.json"), read(answer))
    dest = root / "receipts" / str(time.monotonic_ns())
    dest.mkdir(parents=True)
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if relative.parts[0] in COMMON | {"engine", "receipts", "__pycache__"}:
            continue
        if any(part.startswith(".") for part in relative.parts):
            continue
        if path.suffix not in ALLOWED or not path.is_file() or path.is_symlink():
            continue
        if path.stat().st_size > 2_000_000:
            continue
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    copied = dest / "answer.json"
    assert obtained == score(read(root / "instance.json"), read(copied))
    timing = elapsed(root)
    if timing > DEADLINE:
        raise SystemExit("Copy ended after deadline")
    (dest / "receipt.json").write_text(json.dumps(dict(
        elapsed=round(timing, 3), utc=time.time(), score=obtained,
        answer_sha256=hashlib.sha256(copied.read_bytes()).hexdigest(),
    ), indent=2) + "\n")
    print(f"Sealed score {obtained} at {timing:.3f} seconds")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=("start", "time", "seal"))
    args = cli.parse_args()
    root = Path.cwd()
    if args.action == "start":
        with (root / ".clock.json").open("x") as f:
            json.dump(dict(monotonic=time.monotonic(), utc=time.time()), f)
    if args.action == "seal":
        seal(root)
    else:
        print(f"{DEADLINE - elapsed(root):.3f} seconds left")
