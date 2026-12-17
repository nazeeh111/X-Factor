"""Check the input and independently compute the earliest feasible fixed-order schedule."""
import argparse
from collections import deque
import hashlib
from pathlib import Path

DIGEST = "43d24cd53512be6b0c575b98a655fa2a7410b80474bcd308b56e5e412208cd36"

def read(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Input digest mismatch")
    rows = [tuple(map(int, line.split())) for line in data.splitlines()]
    if len(rows) != 450:
        raise ValueError("Expected 450 operations")
    jobs = [list(range(i, i + 15)) for i in range(0, 450, 15)]
    machines = [[] for _ in range(15)]
    for i, (m, p, s) in enumerate(rows):
        if not (0 <= m < 15 and p > 0 and s >= 0):
            raise ValueError("Invalid operation")
        machines[m].append(i)
    for job in jobs:
        if sorted(rows[i][0] for i in job) != list(range(15)):
            raise ValueError("Invalid job route")
    for machine in machines:
        machine.sort(key=lambda i: rows[i][2])
    for chain in jobs + machines:
        for i, j in zip(chain, chain[1:]):
            if rows[i][2] + rows[i][1] > rows[j][2]:
                raise ValueError("Overlapping operations")
    if max(s + p for m, p, s in rows) != 1783:
        raise ValueError("Unexpected incumbent makespan")
    return rows, jobs, machines

def earliest(rows, jobs, machines):
    succ = [[] for _ in rows]
    deg = [0] * len(rows)
    for chain in jobs + machines:
        for i, j in zip(chain, chain[1:]):
            succ[i].append(j)
            deg[j] += 1
    ready = deque(i for i, d in enumerate(deg) if d == 0)
    start = [0] * len(rows)
    count = 0
    while ready:
        i = ready.popleft()
        count += 1
        for j in succ[i]:
            start[j] = max(start[j], start[i] + rows[i][1])
            deg[j] -= 1
            if deg[j] == 0:
                ready.append(j)
    if count < len(rows):
        return None
    return max(start[i] + row[1] for i, row in enumerate(rows))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default="input.txt")
    args = parser.parse_args()
    rows, jobs, machines = read(args.input)
    value = earliest(rows, jobs, machines)
    if value != 1783:
        raise ValueError("Unexpected earliest makespan")
    print(f"Validated {len(rows)} operations. Earliest fixed-order makespan {value}.")
    counts = dict(cyclic=0, worse=0, equal=0, better=0)
    first = None
    for m, chain in enumerate(machines):
        for i in range(len(chain)-1):
            chain[i], chain[i+1] = chain[i+1], chain[i]
            test = earliest(rows, jobs, machines)
            chain[i], chain[i+1] = chain[i+1], chain[i]
            if test is None:
                counts["cyclic"] += 1
            elif test > value:
                counts["worse"] += 1
            elif test < value:
                counts["better"] += 1
            else:
                counts["equal"] += 1
                if first is None:
                    first = m, i
    print("All 435 single inversions", counts)
    print("First equal, zero-based machine and left rank", first)
    if counts != dict(cyclic=1, worse=383, equal=51, better=0) or first != (0, 3):
        raise ValueError("Unexpected single-inversion outcome")

if __name__ == "__main__":
    main()
