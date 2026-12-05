"""Run independent deterministic annealing starts within one compute worker."""
import json
from pathlib import Path
import subprocess
import sys
import time

subprocess.run(["clang++", "-O3", "-std=c++17", "search.cpp", "-o", "sweep-engine"], check=True)
seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 40
finish = time.monotonic() + seconds
best = json.loads(Path("answer.json").read_text())["score"]
for index, seed in enumerate((1037, 274001, 148731, 75233, 209351, 978761, 297617, 19111, 4927, 43001)):
    candidate = Path("candidate.json")
    candidate.unlink(missing_ok=True)
    try:
        subprocess.run(["./sweep-engine", str(seed), "1400"],
                       timeout=max(.1, min(5, finish-time.monotonic())),
                       stdout=subprocess.DEVNULL, check=True)
    except subprocess.TimeoutExpired:
        pass
    if candidate.exists():
        data = json.loads(candidate.read_text())
        if data["score"] > best:
            best = data["score"]
            Path("sweep-replay.txt").write_text(f"python3 run.py {seed} 1400\n")
            candidate.replace("sweep-best.json")
            print(f"{seed} {best}", flush=True)
    if time.monotonic() >= finish:
        break
