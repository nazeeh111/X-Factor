"""Run a pinned browser in a fresh process. Its only inputs are ordinary reader states."""
from functools import partial
import json
from pathlib import Path
import sys
from time import perf_counter_ns, process_time_ns

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
import xfactor
from integrations.prior_findings import browse

if Path(xfactor.__file__).resolve() != root / "xfactor.py":
    raise ValueError("Wrong reader")
reader = Path("research-runs/reader").resolve()


def search(state, **kwargs):
    start = perf_counter_ns()
    cpu = process_time_ns()
    result = browse(xfactor.peer_records(reader, state, local_only=True),
                    partial(xfactor.attempt_receipt, snapshots={}), **kwargs)
    used = process_time_ns() - cpu
    print(json.dumps([result, perf_counter_ns()-start, used]))
    return result


for index, line in enumerate(sys.stdin.buffer):
    state = json.loads(line)
    if not index:
        page = 1
        references = []
        while True:
            report = search(state, page=page)
            references.extend(row["ref"] for group in report["runs"] for row in group["findings"])
            if page == report["pages"]:
                break
            if page > 100:
                raise ValueError("Unbounded listing")
            page += 1
        for start in range(0, len(references), 3):
            search(state, pick=references[start:start+3])
    words = [state["objective"]]
    if state.get("user_context"):
        words.append(state["user_context"][-1]["text"])
    search(state, query=" ".join(words).strip())
