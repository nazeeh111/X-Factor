"""Record the process-group command's CPU and stop it at the desk deadline."""
import json
import os
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path

from clock import DEADLINE, elapsed

root = Path.cwd()
start = time.monotonic()
remaining = DEADLINE - elapsed(root)
command = sys.argv[1:]
if command[:1] == ["--"]:
    command = command[1:]
if remaining <= 0:
    raise SystemExit("Desk deadline passed")
environment = os.environ | {key: "1" for key in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)}
process = subprocess.Popen(command, start_new_session=True, env=environment)
try:
    process.wait(timeout=remaining)
except (subprocess.TimeoutExpired, KeyboardInterrupt):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()
result = process.returncode
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
row = dict(command=command, wall=round(time.monotonic()-start, 4),
           user=round(usage.ru_utime, 4), system=round(usage.ru_stime, 4), code=result)
with Path("cpu.jsonl").open("a") as f:
    f.write(json.dumps(row) + "\n")
raise SystemExit(result if result >= 0 else 128 - result)
