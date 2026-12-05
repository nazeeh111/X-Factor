"""Independent finite infeasibility test using precedence and interval capacity.

Each newly forced arc is necessary at the specified makespan. A dead branch
can certify exclusion. Failure to derive a contradiction is inconclusive.
"""

import functools
import json
import operator
from collections import deque
from itertools import combinations, pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "field-research" / "ta32"
H = 1782


def inputs():
    values = [int(v) for v in (DATA / "ta32.txt").read_text().split()]
    jobs, machines = values[:2]
    station = values[2::2]
    duration = values[3::2]
    starts = functools.reduce(
        operator.iadd, json.loads((DATA / "witness.json").read_text())["starts"], []
    )
    chains = [
        sorted((i for i, m in enumerate(station) if m == k), key=starts.__getitem__)
        for k in range(machines)
    ]
    job_arcs = [(i - 1, i) for i in range(jobs * machines) if i % machines]
    return duration, chains, job_arcs


DUR, CHAINS, JOB_ARCS = inputs()


def bounds(arcs):
    """Longest paths on both sides, excluding the operation's own duration."""
    pred_count = [0] * len(DUR)
    succ = [[] for _ in DUR]
    for i, j in arcs:
        succ[i].append(j)
        pred_count[j] += 1
    order = deque(i for i, d in enumerate(pred_count) if d == 0)
    forward = []
    earliest = [0] * len(DUR)
    while order:
        i = order.popleft()
        forward.append(i)
        end = earliest[i] + DUR[i]
        for j in succ[i]:
            earliest[j] = max(earliest[j], end)
            pred_count[j] -= 1
            if pred_count[j] == 0:
                order.append(j)
    if len(forward) != len(DUR):
        return None
    tail = [0] * len(DUR)
    for i in reversed(forward):
        for j in succ[i]:
            tail[i] = max(tail[i], DUR[j] + tail[j])
    return earliest, tail


def arcs_for(free):
    arcs = set(JOB_ARCS)
    for m, chain in enumerate(CHAINS):
        if m not in free:
            arcs.update(pairwise(chain))
    return arcs


def retained(free):
    earliest, _ = bounds(arcs_for(free))
    return max(e + p for e, p in zip(earliest, DUR))


def overloaded(group, release, tail, horizon):
    # All jobs with release >= a and completion <= b must fit into [a,b].
    by_deadline = sorted(group, key=lambda i: horizon - tail[i])
    for a in {release[i] for i in group}:
        required = 0
        for j in by_deadline:
            if release[j] >= a:
                required += DUR[j]
                if a + required > horizon - tail[j]:
                    return True
    return False


def propagate(free, arcs, horizon):
    pairs = [(i, j) for m in free for i, j in combinations(CHAINS[m], 2)]
    while True:
        windows = bounds(arcs)
        if windows is None:
            return "cycle"
        release, tail = windows
        if any(a + p + b > horizon for a, p, b in zip(release, DUR, tail)):
            return "path"
        if any(overloaded(CHAINS[m], release, tail, horizon) for m in free):
            return "capacity"
        new = set()
        for i, j in pairs:
            if release[i] + DUR[i] + DUR[j] + tail[j] > horizon:
                new.add((j, i))
            if release[j] + DUR[j] + DUR[i] + tail[i] > horizon:
                new.add((i, j))
        if new <= arcs:
            return "unknown"
        arcs.update(new)


def analyze():
    result = {}
    for size in (2, 3):
        outcome = {}
        for free in combinations(range(15), size):
            floor = retained(free)
            verdict = "retained" if floor > H else propagate(free, arcs_for(free), H)
            outcome[",".join(map(str, free))] = [floor, verdict]
        result[str(size)] = outcome
    return result


if __name__ == "__main__":
    result = analyze()
    print(json.dumps(result, sort_keys=True, indent=2))
