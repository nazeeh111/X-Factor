"""A fresh process for each frozen reader. Receives only ordinary native reader states."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns, process_time_ns

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
import xfactor

if Path(xfactor.__file__).resolve() != root / "xfactor.py":
    raise ValueError("Reader path mismatch")
reader = Path("research-runs/reader").resolve()
for item in sys.stdin.buffer:
    state = json.loads(item)
    start = perf_counter_ns()
    cpu = process_time_ns()
    leads = xfactor.context(reader, state)
    used = process_time_ns() - cpu
    print(json.dumps([leads, perf_counter_ns()-start, used], ensure_ascii=True))
