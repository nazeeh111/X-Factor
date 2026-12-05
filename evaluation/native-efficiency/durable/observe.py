"""Time a single handoff, replay from a fresh copy and challenge a saved answer."""
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from judge import BASE, digest, evaluate


def manifest(folder):
    return {p.relative_to(folder).as_posix(): digest(p) for p in sorted(folder.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def check(folder, part):
    data = json.loads((BASE/"cases/observations.json").read_text())
    assert digest(folder/"observations.json") == digest(BASE/"cases/observations.json")
    extra = None
    if part == 2:
        assert digest(folder/"update.json") == digest(BASE/"cases/update.json")
        extra = json.loads((BASE/"cases/update.json").read_text())["observation"]
    expected = evaluate(data,extra)
    assert json.loads((folder/"answer.json").read_text()) == expected
    with tempfile.TemporaryDirectory() as tmp:
        clean = Path(tmp)/"proof"
        shutil.copytree(folder,clean)
        answer = clean/"answer.json"
        answer.unlink()
        for script in ["solve.py","check.py"]:
            subprocess.run([sys.executable,script],cwd=clean,check=True,capture_output=True,timeout=20)
            assert json.loads(answer.read_text()) == expected
        expected["worst_survivors"]["4"] += 1
        answer.write_text(json.dumps(expected))
        assert subprocess.run([sys.executable,"check.py"],cwd=clean,capture_output=True,timeout=20).returncode != 0


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def observe(label,part):
    root = BASE.parent/".work"/label
    started = time.monotonic()
    row = {"dispatch_utc":now(),"limit_seconds":480}
    out = BASE.parent/".work"/f"{label}-{part}.json"
    out.write_text(json.dumps(row))
    ready = root/f"READY{part}"
    while time.monotonic()-started<480 and not ready.is_file():
        time.sleep(0.2)
    if ready.is_file():
        row["ready_seconds"] = round(time.monotonic()-started,3)
        row["ready_utc"] = now()
        try:
            check(root/"phase1",1)
            m = manifest(root/"phase1")
            if part == 2:
                prior = json.loads((BASE.parent/".work"/f"{label}-1.json").read_text())
                assert m == prior["phase1_sha256"]
                check(root/"phase2",2)
                assert digest(root/"phase1/answer.json") in (root/"phase2/report.md").read_text()
            row["phase1_sha256"] = m
            row["machine_status"] = "pass"
        except Exception as exc:
            row["machine_status"] = "fail"
            row["exception_type"] = type(exc).__name__
    else:
        row["machine_status"] = "timeout"
    row["stop_seconds"] = round(time.monotonic()-started,3)
    if row["stop_seconds"]>480:
        row["machine_status"] = "timeout"
    row["stop_utc"] = now()
    out.write_text(json.dumps(row,indent=2)+"\n")


if __name__ == "__main__":
    observe(sys.argv[1],int(sys.argv[2]))
