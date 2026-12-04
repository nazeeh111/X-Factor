"""Coordinator-owned monitor for sealing on-time scientific submissions."""
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import time


def publish(path, data):
    """Readers see either the previous complete file or all the new bytes."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as pending:
        name = Path(pending.name)
        try:
            pending.write(data)
            pending.flush()
            os.fsync(pending.fileno())
        except BaseException:
            name.unlink(missing_ok=True)
            raise
    try:
        name.replace(path)
    finally:
        name.unlink(missing_ok=True)


def record(path, value):
    publish(path, (json.dumps(value, indent=2) + "\n").encode())


def stable_file(path, deadline, limit=None):
    """Read one regular-file revision, keeping its own timestamp across replacement."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as ex:
        if ex.errno in {errno.ENOENT, errno.ENOTDIR, errno.ELOOP}:
            return None
        raise
    before = os.fstat(fd)
    if not stat.S_ISREG(before.st_mode) or before.st_mtime > deadline:
        os.close(fd)
        return None
    with os.fdopen(fd, "rb", closefd=True) as source:
        if limit is not None and before.st_size > limit:
            return None
        data = source.read() if limit is None else source.read(limit + 1)
        after = os.fstat(source.fileno())
        if (before.st_mtime_ns != after.st_mtime_ns or before.st_ctime_ns != after.st_ctime_ns
                or before.st_size != len(data)):
            return None
        return data, before.st_mtime


def run(desk, output, seconds):
    if seconds <= 0 or not desk.is_dir() or (desk / "clock.json").exists() or (desk / "DONE").exists():
        raise ValueError("Use a prepared desk with a fresh clock and a positive allowance.")
    output.mkdir(parents=True, exist_ok=False)
    start, utc = time.monotonic(), time.time()
    clock = {"start_mono": start, "start_utc_unix": utc, "seconds": seconds}
    seen, records, last = set(), [], None
    partial = output / "partial-receipt.json"

    def checkpoint():
        record(partial, dict(clock, status="incomplete", observed_seconds=time.monotonic() - start,
                             submissions=records, last=last))

    checkpoint()
    record(desk / "clock.json", clock)
    print("Clock started", flush=True)
    while True:
        candidate = stable_file(desk / "final.json", utc + seconds, limit=4_000_000)
        if candidate is not None:
            content, modified = candidate
            try:
                json.loads(content)
            except (UnicodeError, ValueError):
                pass
            else:
                key = hashlib.sha256(content).hexdigest()
                if key != last:
                    observed = time.monotonic() - start
                    if key not in seen:
                        publish(output / (key + ".json"), content)
                        records.append({"seconds": max(0, min(seconds, modified - utc)),
                                        "observed_seconds": observed, "sha256": key})
                        seen.add(key)
                    last = key
                    checkpoint()
        elapsed = time.monotonic() - start
        if elapsed >= seconds or (desk / "DONE").is_file():
            break
        time.sleep(min(0.1, seconds - elapsed))

    artifacts = {}
    files = [desk / "report.md", desk / "events.jsonl"]
    evidence = desk / "evidence"
    if evidence.is_dir() and not evidence.is_symlink():
        files.extend(p for p in sorted(evidence.rglob("*"))
                     if p.is_file() and p.resolve().is_relative_to(evidence.resolve()))
    for path in files:
        revision = stable_file(path, utc + seconds)
        if revision is not None:
            content, _ = revision
            name = path.relative_to(desk)
            dest = output / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            publish(dest, content)
            artifacts[name.as_posix()] = hashlib.sha256(content).hexdigest()
    receipt = dict(clock, status="complete", closed_seconds=min(seconds, time.monotonic()-start),
                   submissions=records, last=last, artifacts=artifacts)
    record(output / "receipt.json", receipt)
    partial.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("desk", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seconds", type=int, required=True)
    args = parser.parse_args()
    run(args.desk.resolve(), args.output.resolve(), args.seconds)
