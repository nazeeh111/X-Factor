"""One-node scientific operations shared by all three search drivers in this comparison."""

import atexit
import subprocess
from pathlib import Path

worker = None


def root(problem):
    if problem["family"] == "scheduling":
        return [6525, []]
    # A global permutation of the three color names lets vertex zero use color zero.
    return [3 * problem["vertices"], [1] + [7] * (problem["vertices"] - 1)]


def scheduling(problem, path):
    global worker
    if worker is None:
        worker = subprocess.Popen(["./oracle"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        atexit.register(stop_worker)
        worker.stdin.write(Path("header.txt").read_text())
    orders = " ".join(f"{a} {b}" for a, b in path)
    worker.stdin.write(f"{problem['mask']} {len(path)} {orders}\n")
    worker.stdin.flush()
    row = list(map(int, worker.stdout.readline().split()))
    if row == [-1]:
        return {"closed": "propagation"}
    if row[:1] == [1] and len(row) == 451:
        return {"witness": row[1:]}
    if len(row) != 3 or row[0] != 0:
        raise ValueError(f"unexpected scheduling verdict {row}")
    a, b = row[1:]
    rank = 6525 - len(path) - 1
    return {"split": [[rank, path + [[a, b]]], [rank, path + [[b, a]]]]}


def stop_worker():
    if worker is not None:
        worker.stdin.close()
        worker.wait()


def color(problem, domains):
    domains = list(domains)
    edges = problem["edges"]
    while True:
        earlier = domains[:]
        for u, v in edges:
            for i, j in [(u, v), (v, u)]:
                if domains[i] in (1, 2, 4):
                    domains[j] &= ~domains[i]
                    if not domains[j]:
                        return {"closed": [i, j]}
        if domains == earlier:
            break
    choices = [(d.bit_count(), i) for i, d in enumerate(domains) if d.bit_count() > 1]
    if not choices:
        return {"witness": domains}
    _, v = min(choices)
    bit = domains[v] & -domains[v]
    children = []
    for available in (bit, domains[v] ^ bit):
        child = domains[:]
        child[v] = available
        children.append([sum(x.bit_count() for x in child), child])
    return {"split": children}


def expand(problem, state):
    return scheduling(problem, state) if problem["family"] == "scheduling" else color(problem, state)
