"""Common trial clock. Invoke 'run' for each shell command after start."""
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

WALL, CPU = 480, 60
state = Path(".budget")
action, *args = sys.argv[1:]
if action == "start":
    with state.open("x") as file:
        json.dump({"start": time.monotonic(), "cpu": 0.0}, file)
    print(Path("BRIEF.md").read_text())
    sys.exit()
budget = json.loads(state.read_text())
elapsed = lambda: time.monotonic() - budget["start"]
if elapsed() > WALL or budget["cpu"] >= CPU:
    sys.exit("Budget exhausted")
if action == "run":
    def limit_cpu():
        seconds = max(1, math.ceil(CPU - budget["cpu"]))
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds))
    def usage():
        use = resource.getrusage(resource.RUSAGE_CHILDREN)
        return use.ru_utime + use.ru_stime
    before = usage()
    try:
        result = subprocess.run(args, timeout=max(.01, WALL - elapsed()), preexec_fn=limit_cpu)
    finally:
        budget["cpu"] += usage() - before
        state.write_text(json.dumps(budget))
    sys.exit(result.returncode)
if action == "seal" and args in (["initial"], ["final"]):
    stage = args[0]
    if stage == "final" and not Path("SERVICE.md").is_file():
        sys.exit("Service record not yet available")
    names = ["initial.json"] if stage == "initial" else ["final.json", "report.md", "solve.py"]
    json.loads(Path(names[0]).read_text())
    items = {name: Path(name).read_bytes() for name in names}
    entry = Path("seals", stage)
    entry.mkdir(parents=True)
    for name, data in items.items():
        (entry / name).write_bytes(data)
    receipt = {"elapsed_s": round(elapsed(), 4), "child_cpu_s": round(budget["cpu"], 4),
               "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in items.items()}}
    (entry / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))
else:
    sys.exit("Use start, run COMMAND..., or seal initial|final")
