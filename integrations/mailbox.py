#!/usr/bin/env python3
"""JSON model transport for hosts that cannot launch a second authenticated CLI."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time

LIMIT=1_048_576


def key(request_id):
    return hashlib.sha256(request_id.encode("utf-8")).hexdigest()

def encoded_packet(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()

def packet_bytes(path):
    """Return at most a bounded diagnostic prefix and the observed file size."""
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as source:
        info=os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Expected a regular mailbox packet")
        value=source.read(LIMIT+1)
        return value,max(info.st_size,len(value))


def publish(path, obj, *, refresh_budget=False):
    encoded = encoded_packet(obj)
    if len(encoded)>LIMIT:
        raise ValueError("packet exceeds 1 MiB")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(encoded)
        f.flush()
        os.fsync(f.fileno())
    try:
        try:
            os.link(f.name, path)
        except FileExistsError:
            previous, _ = packet_bytes(path)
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

def request(directory, obj, timeout=None, *, cancel_marker=None):
    """Publish once and wait for an atomic reply within the configured deadline."""
    deadline=None if timeout is None else time.monotonic()+timeout
    directory.mkdir(parents=True,exist_ok=True)
    stem=key(obj["request_id"])
    publish(directory/(stem+".request.json"),obj,refresh_budget=True)
    path=directory/(stem+".answer.json")
    delay=.01
    while True:
        if cancel_marker is not None and cancel_marker.is_file():
            publish(directory/(stem+".cancelled.json"), {"request_id":obj["request_id"]})
            return None
        if deadline is not None and time.monotonic()>=deadline:
            raise subprocess.TimeoutExpired(["mailbox","request",str(directory)],timeout)
        try:
            return packet_bytes(path)
        except FileNotFoundError:
            left=delay if deadline is None else max(0.,deadline-time.monotonic())
            time.sleep(min(delay,left))
            delay=min(.15,delay*2)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["request", "answer", "pending"])
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    a.directory.mkdir(parents=True, exist_ok=True)
    if a.mode == "pending":
        for path in sorted(a.directory.glob("*.request.json")):
            if not any(path.with_suffix("").with_suffix(suffix).exists()
                       for suffix in (".answer.json", ".cancelled.json")):
                print(path.resolve())
        return
    raw = sys.stdin.buffer.read(LIMIT+1)
    if len(raw) > LIMIT:
        raise ValueError("packet exceeds 1 MiB")
    obj = json.loads(raw)
    if a.mode == "answer":
        stem = key(obj["request_id"])
        if (a.directory/(stem+".cancelled.json")).exists():
            raise ValueError("request cancelled")
        stored, _ = packet_bytes(a.directory/(stem+".request.json"))
        if json.loads(stored)["request_id"] != obj["request_id"]:
            raise ValueError("request identity mismatch")
        publish(a.directory/(stem+".answer.json"),obj)
        return
    data,size=request(a.directory,obj)
    if size>LIMIT:
        raise ValueError("packet exceeds 1 MiB")
    sys.stdout.buffer.write(data)

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(str(exc))
