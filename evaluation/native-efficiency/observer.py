"""Observe a single dispatch, recording endpoint arrival and clean verification."""
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from shutil import copy2

from judge import BASE, verify


def replay(source):
    with tempfile.TemporaryDirectory() as scratch:
        temp = Path(scratch)
        for name in ("solve.py", "check.py", "answer.json", "report.md", "amber.json", "lilac.json"):
            copy2(source/name, temp/name)
        for name in ("amber.json","lilac.json"):
            assert (temp/name).read_bytes() == (BASE/"cases"/name).read_bytes()
        verify(temp)
        original = json.loads((temp/"answer.json").read_text())
        (temp/"answer.json").unlink()
        for script in ["solve.py", "check.py"]:
            subprocess.run([sys.executable,script],cwd=temp,check=True,capture_output=True,timeout=20)
            assert json.loads((temp/"answer.json").read_text()) == original
        original["amber"]["modes"]["flat"]["interval"][1] += 1
        (temp/"answer.json").write_text(json.dumps(original))
        p = subprocess.run([sys.executable,"check.py"],cwd=temp,capture_output=True,timeout=20)
        assert p.returncode != 0, "Checker accepted tampered endpoint"


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def observe(label):
    source = BASE/".work"/label
    started = time.monotonic()
    row = {"dispatch_utc": utc(), "limit_seconds": 600}
    (source/"dispatch.json").write_text(json.dumps(row))
    while time.monotonic()-started < 600 and not (source/"delivery"/"READY").is_file():
        time.sleep(0.2)
    if (source/"delivery"/"READY").is_file():
        row["ready_seconds"] = round(time.monotonic()-started, 3)
        row["ready_utc"] = utc()
        try:
            replay(source/"delivery")
            row["machine_status"] = "pass"
        except Exception as exc:
            row["machine_status"] = "fail"
            row["exception_type"] = type(exc).__name__
    else:
        row["machine_status"] = "timeout"
    row["stop_seconds"] = round(time.monotonic()-started,3)
    row["stop_utc"] = utc()
    (source/"receipt.json").write_text(json.dumps(row,indent=2)+"\n")


if __name__ == "__main__":
    observe(sys.argv[1])
