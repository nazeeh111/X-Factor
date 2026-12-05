#!/usr/bin/env python3
"""JSON model transport for hosts that cannot launch a second authenticated CLI."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

def key(request_id):
    return hashlib.sha256(request_id.encode("utf-8")).hexdigest()

def encoded_packet(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()

def publish(path, obj, *, refresh_budget=False):
    encoded = encoded_packet(obj)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(encoded)
        f.flush()
        os.fsync(f.fileno())
    try:
        try:
            os.link(f.name, path)
        except FileExistsError:
            previous = path.read_bytes()
            if previous == encoded:
                return
            if refresh_budget and type(obj.get("remaining")) is int:
                original = json.loads(previous)
                if isinstance(original, dict) and type(original.get("remaining")) is int:
                    original["remaining"] = obj["remaining"]
                    if encoded_packet(original) == encoded:
                        # The current allocation can change while this same scientific request is pending.
                        os.replace(f.name, path)
                        return
            raise ValueError("conflicting packet for this request")
    finally:
        Path(f.name).unlink(missing_ok=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["request", "answer", "pending"])
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    a.directory.mkdir(parents=True, exist_ok=True)
    if a.mode == "pending":
        for path in sorted(a.directory.glob("*.request.json")):
            if not path.with_suffix("").with_suffix(".answer.json").exists():
                print(path.resolve())
        return
    raw = sys.stdin.buffer.read(1048577)
    if len(raw) > 1048576:
        raise ValueError("packet exceeds 1 MiB")
    obj = json.loads(raw)
    stem = key(obj["request_id"])
    request = a.directory / (stem + ".request.json")
    answer = a.directory / (stem + ".answer.json")
    if a.mode == "answer":
        if json.loads(request.read_text())["request_id"] != obj["request_id"]:
            raise ValueError("request identity mismatch")
        publish(answer, obj)
        return
    publish(request, obj, refresh_budget=True)
    while not answer.exists():
        time.sleep(0.15)
    sys.stdout.buffer.write(answer.read_bytes())

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(str(exc))
