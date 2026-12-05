"""Score complete independently checked roots after a file-only handoff."""

import argparse
import hashlib
import itertools
import json
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import oracles
from build_oracle import FIELD, HERE, build

METHODS = ("restart", "direct-saved", "frontier", "uninterrupted")


def cases():
    trees = {
        int(key): value for key, value in json.loads((FIELD / "extension/branches.json").read_text()).items()
    }
    order = lambda m: hashlib.sha256(str(m).encode()).digest()
    known = sorted((m for m, t in trees.items() if m.bit_count() == 12 and t[0] != "L"), key=order)[:12]
    unknown = [m for m in range(32768) if m.bit_count() == 12 and not any(m & ~k == 0 for k in trees)]
    if len(unknown) != 46:
        raise ValueError("starting scientific frontier changed")
    result = [
        {"family": "scheduling", "mask": m, "name": f"{scope}-{m}"}
        for scope, group in (("archived", known), ("open", sorted(unknown, key=order)[:6]))
        for m in group
    ]
    # The Mycielski graph of the odd five-cycle needs four colors. Removing one
    # edge gives a mixture of three-colorable variants; check each independently.
    cycle = [(i, (i + 1) % 5) for i in range(5)]
    base = (
        cycle
        + [(u + 5, v) for u, v in cycle]
        + [(v + 5, u) for u, v in cycle]
        + [(i + 5, 10) for i in range(5)]
    )
    for seed in range(12):
        rng = random.Random(1103 + seed)
        labels = list(range(11))
        rng.shuffle(labels)
        edges = base[:]
        if seed % 2:
            edges.pop(rng.randrange(len(edges)))
        result.append(
            {
                "family": "coloring",
                "vertices": 11,
                "edges": [[labels[u], labels[v]] for u, v in edges],
                "name": f"color-{seed}",
            }
        )
    return result


def exact_color(case):
    for assignment in itertools.product(range(3), repeat=case["vertices"] - 1):
        colors = (0,) + assignment
        if all(colors[u] != colors[v] for u, v in case["edges"]):
            return True
    return False


def tree_tokens(case, table):
    def visit(key):
        row = table[json.dumps(key, sort_keys=True, separators=(",", ":"))]
        if "closed" in row:
            return ["L"]
        first, second = row["split"]
        a, b = first[1][-1]
        if not (first[1] == key[1] + [[a, b]] and second[1] == key[1] + [[b, a]]):
            raise ValueError("nonexhaustive ordering")
        return [f"{a},{b}", *visit(first), *visit(second)]

    return visit(oracles.root(case))


def measure(work):
    checker_header = build(work)
    problems = cases()
    (work / "cases.json").write_text(json.dumps(problems))
    expected = {case["name"]: exact_color(case) for case in problems if case["family"] == "coloring"}
    summaries = {}
    statuses = {}
    for method in METHODS:
        nphase = 1 if method == "uninterrupted" else 2
        phases, wall = [], []
        for phase in range(nphase):
            start = time.perf_counter()
            subprocess.run(
                [sys.executable, "-B", str(HERE / "session.py"), method, str(64 // nphase), str(phase)],
                cwd=work,
                check=True,
            )
            wall.append(round(time.perf_counter() - start, 4))
            phases.append(json.loads((work / f"{method}-{phase}.json").read_text()))
        group = {}
        verdicts = []
        checked = []
        for i, case in enumerate(problems):
            name = case["name"]
            group_key = name.split("-")[0]
            totals = group.setdefault(
                group_key, {"roots": 0, "decided": 0, "queries": 0, "repeat_queries": 0}
            )
            totals["roots"] += 1
            queries = [q for phase in phases for q in phase[i]["queries"]]
            totals["queries"] += len(queries)
            totals["repeat_queries"] += len(queries) - len(set(queries))
            gstatus = phases[-1][i]["status"]
            verdicts.append(gstatus)
            if gstatus == "incomplete":
                continue
            totals["decided"] += 1
            if case["family"] == "scheduling":
                if gstatus != "tree_closed":
                    raise ValueError("unexpected schedule requires a separate witness check")
                table = json.loads((work / method / (name + ".proof")).read_text())
                tokens = tree_tokens(case, table)
                checked.append(f"{case['mask']} {len(tokens)} {' '.join(tokens)}\n")
            else:
                if (gstatus == "witness") != expected[name]:
                    raise ValueError(f"incorrect coloring conclusion for {name}")
                if gstatus == "witness":
                    table = json.loads((work / method / (name + ".proof")).read_text())
                    witness = next(r["witness"] for r in table.values() if "witness" in r)
                    if set(witness) - {1, 2, 4} or not all(
                        witness[u] != witness[v] for u, v in case["edges"]
                    ):
                        raise ValueError("invalid coloring")
        for horizon in [1782, 1783]:
            if checked:
                subprocess.run(
                    [work / "checker", str(horizon)],
                    input=checker_header + "".join(checked),
                    text=True,
                    capture_output=True,
                    check=True,
                )
        statuses[method] = verdicts
        summaries[method] = {"groups": group, "wall_seconds": wall}
    if statuses["frontier"] != statuses["uninterrupted"] or statuses["frontier"] != statuses["direct-saved"]:
        raise ValueError("a saved handoff changed a scientific outcome relative to continuous DFS")
    probe = int(next(str(c["mask"]) for c in problems if c["name"].startswith("archived-")))
    bad = subprocess.run(
        [work / "checker", "1782"],
        check=False,
        input=checker_header + f"{probe} 1 L\n",
        text=True,
        capture_output=True,
    )
    if bad.returncode == 0 or "unproved leaf" not in bad.stderr:
        raise ValueError("unsupported exclusion control failed")
    return {
        "cases": [c["name"] for c in problems],
        "outcomes": statuses,
        "methods": summaries,
        "independent_checks": "scheduling partition at 1782 and incumbent-compatible paths at 1783; exact three-color enumeration and submitted witnesses; incomplete tree rejected",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="replace results.json with a fresh run, including host wall time"
    )
    args = parser.parse_args()
    scratch = HERE.parents[1] / ".validation"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        dir=scratch, prefix="proof-frontier-", ignore_cleanup_errors=True
    ) as tmp:
        report = measure(Path(tmp))
    print(json.dumps(report["methods"], indent=2))
    if args.write:
        (HERE / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    else:
        old = json.loads((HERE / "results.json").read_text())
        for obj in (old, report):
            for method in obj["methods"].values():
                method.pop("wall_seconds")
        if old != report:
            raise ValueError("replay changed a measured scientific outcome")


if __name__ == "__main__":
    main()
