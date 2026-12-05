"""Each invocation starts a fresh interpreter. The only handoff is the specified work directory."""

import argparse
import hashlib
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
import frontier_prototype as frontier
import oracles


def direct(root, expand, budget, store, retain):
    if store.exists():
        memory = json.loads(store.read_text())
        if memory["status"] != "incomplete" or retain:
            queue, table = memory["queue"], memory["table"]
        else:
            queue, table = [root], {}
    else:
        queue, table = [root], {}
    calls = 0
    while calls < budget and queue and not any("witness" in row for row in table.values()):
        rank, state = queue.pop()
        key = frontier.encoded([rank, state])
        if key in table:
            continue
        outcome = expand(state)
        table[key] = outcome
        calls += 1
        if "split" in outcome:
            queue.extend(reversed(outcome["split"]))
    pending = [n for n in queue if frontier.encoded(n) not in table]
    status = (
        "witness"
        if any("witness" in row for row in table.values())
        else "incomplete"
        if pending or any("unknown" in row for row in table.values())
        else "tree_closed"
    )
    memory = {"queue": pending, "table": table, "status": status}
    temp = store.with_suffix(".partial")
    temp.write_text(frontier.encoded(memory))
    temp.replace(store)
    return status, table


def main():
    p = argparse.ArgumentParser()
    p.add_argument("method", choices=("restart", "direct-saved", "frontier", "uninterrupted"))
    p.add_argument("budget", type=int)
    p.add_argument("phase", type=int)
    args = p.parse_args()
    dependency_files = [HERE / "oracles.py", Path("oracle"), Path("header.txt")]
    binding = [hashlib.sha256(f.read_bytes()).hexdigest() for f in dependency_files]
    records = []
    for case in json.loads(Path("cases.json").read_text()):
        name = case["name"]
        path = Path(args.method) / name
        path.parent.mkdir(exist_ok=True)
        calls = []

        def expand(state, calls=calls, case=case):
            calls.append(hashlib.sha256(frontier.encoded(state).encode()).hexdigest())
            return oracles.expand(case, state)

        start = time.perf_counter()
        root = oracles.root(case)
        if args.method == "frontier":
            result = frontier.run(path, [binding, case], root, expand, args.budget, include_proof=True)
            status = result["status"]
            table = {
                frontier.encoded(key): outcome for key, outcome in result["nodes"] if outcome is not None
            }
        else:
            status, table = direct(root, expand, args.budget, path, args.method != "restart")
        seconds = time.perf_counter() - start
        if status != "incomplete":
            (path.parent / (name + ".proof")).write_text(frontier.encoded(table))
        records.append({"case": name, "status": status, "queries": calls, "seconds": round(seconds, 6)})
    Path(f"{args.method}-{args.phase}.json").write_text(frontier.encoded(records))


if __name__ == "__main__":
    main()
