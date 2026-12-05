"""Reproduce the first score-245 search in an isolated child of the desk."""
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path.cwd()
with tempfile.TemporaryDirectory(prefix=".replay-", dir=root, ignore_cleanup_errors=True) as scratch:
    replay = Path(scratch)
    for filename in ("search.cpp", "audit.py", "instance.json", "check.py", "clock.py", "meter.py"):
        shutil.copyfile(root / filename, replay / filename)
    shutil.copyfile(root / "incumbent.json", replay / "answer.json")
    subprocess.run(["python3", "clock.py", "start"], cwd=replay, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["clang++", "-O3", "-std=c++17", "search.cpp", "-o", "search"], cwd=replay, check=True)
    subprocess.run(["./search", "483921", "35"], cwd=replay, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    score = subprocess.check_output(["python3", "check.py", "answer.json"], cwd=replay, text=True).strip()
    assert int(score) >= 245, score
    subprocess.run(["python3", "audit.py", "answer.json"], cwd=replay, check=True)
    print(f"Replay score {score}")
