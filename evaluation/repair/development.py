"""Public development controls for correction diagnostics on long ledgers."""
from collections import Counter
from pathlib import Path
from time import process_time
import json
import runpy
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import xfactor
from integrations import lineage


def require(test, why):
    if not test:
        raise ValueError(why)


def measure(fn, state):
    begin = process_time()
    view = fn(state)
    packet = json.dumps(view, indent=2, ensure_ascii=False).encode()
    return view, dict(size=len(packet), cpu=round(process_time()-begin, 6))


def exercise():
    make = runpy.run_path(str(ROOT / "evaluation/lineage-cost/worker.py"),
                            init_globals=dict(lineage=lineage))["make"]
    with TemporaryDirectory() as root:
        work = Path(root).resolve()
        for chain in (True, False):
            for length in (64, 1200):
                state = make(work, length, chain=chain)
                before = lineage.digest(state)
                for changed in ([], ["step"], ["seed", "step"]):
                    for name in changed:
                        (work/name).write_text("changed")
                    trace, full = measure(lineage.trace, state)
                    impact, short = measure(lineage.impact, state)
                    rows = trace["findings"]
                    states = Counter(r["state"] for r in rows)
                    require(impact["counts"] == states, "Status count")
                    data = {r["attempt"]:r for r in impact["noncurrent"]}
                    require(list(data) == [r["attempt"] for r in rows if r["state"] != "current"],
                            "Wrong changed set")
                    for n, item in data.items():
                        own = "seed" if n == 1 else "step"
                        require(item.get("changed_inputs", []) == ([own] if own in changed else []),
                                "Missing direct change")
                        p = n-1 if chain else n//2
                        require(item.get("invalidated_by", []) == ([p] if p in data else []),
                                "Wrong parent set")
                    require(lineage.digest(state) == before, "Reader changed history")
                    yield dict(chain=chain, length=length, changed=changed, counts=states,
                               full=full, compact=short)


if __name__ == "__main__":
    for row in exercise():
        print(json.dumps(row), flush=True)
