"""Seal on-time scientific submissions for independent, post-run grading."""
import argparse
import hashlib
import json
from pathlib import Path
import time


def run(desk, output, seconds):
    if seconds <= 0 or not desk.is_dir() or (desk / "clock.json").exists() or (desk / "DONE").exists():
        raise ValueError("Use a prepared desk with a fresh clock and a positive allowance.")
    output.mkdir(parents=True, exist_ok=False)
    start, utc = time.monotonic(), time.time()
    clock = {"start_mono": start, "start_utc_unix": utc, "seconds": seconds}
    (desk / "clock.json").write_text(json.dumps(clock))
    print("Clock started", flush=True)
    seen, last = set(), None
    records = []
    while True:
        elapsed = time.monotonic() - start
        path = desk / "final.json"
        if path.is_file() and not path.is_symlink():
            stat = path.stat()
            if stat.st_mtime <= utc + seconds and stat.st_size <= 4_000_000:
                content = path.read_bytes()
                try:
                    json.loads(content)
                except (UnicodeError, ValueError):
                    pass
                else:
                    key = hashlib.sha256(content).hexdigest()
                    last = key
                    if key not in seen:
                        (output / (key + ".json")).write_bytes(content)
                        records.append({"seconds": max(0, min(seconds, stat.st_mtime - utc)), "sha256": key})
                        seen.add(key)
        if elapsed >= seconds or (desk / "DONE").is_file():
            break
        time.sleep(min(0.1, seconds - elapsed))
    artifacts = {}
    for name in ("report.md", "events.jsonl"):
        path = desk / name
        if path.is_file() and not path.is_symlink() and path.stat().st_mtime <= utc + seconds:
            content = path.read_bytes()
            (output / name).write_bytes(content)
            artifacts[name] = hashlib.sha256(content).hexdigest()
    evidence = desk / "evidence"
    if evidence.is_dir() and not evidence.is_symlink():
        for path in sorted(evidence.rglob("*")):
            if (not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(evidence.resolve())
                    or path.stat().st_mtime > utc + seconds):
                continue
            name = path.relative_to(desk)
            dest = output / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            data = path.read_bytes()
            dest.write_bytes(data)
            artifacts[name.as_posix()] = hashlib.sha256(data).hexdigest()
    receipt = dict(clock, closed_seconds=min(seconds, time.monotonic()-start),
                   submissions=records, last=last, artifacts=artifacts)
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("desk", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seconds", type=int, required=True)
    args = parser.parse_args()
    run(args.desk.resolve(), args.output.resolve(), args.seconds)
