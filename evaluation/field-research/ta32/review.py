"""Independently replay the incumbent and retained-machine precedence bounds."""
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    values = [int(x) for x in (HERE / "ta32.txt").read_text().split()]
    jobs, machines = values[:2]
    starts = json.loads((HERE / "witness.json").read_text())["starts"]
    assert len(values) == 2 + 2 * jobs * machines
    assert len(starts) == jobs and all(len(row) == machines for row in starts)
    operations = []
    loads = [0] * machines
    for job, row in enumerate(starts):
        seen = set()
        for k, start in enumerate(row):
            i = 2 + 2 * (job * machines + k)
            machine, duration = values[i:i + 2]
            assert machine not in seen and 0 <= machine < machines and duration > 0
            assert type(start) is int and start >= 0
            if k:
                assert row[k-1] + values[i-1] <= start
            seen.add(machine)
            loads[machine] += duration
            operations.append((start, job, machine, duration))
    operations.sort()
    # Positive durations make the given feasible start order topological
    # for every subset of its precedence constraints.
    finish = [0] * machines
    for start, _, machine, duration in operations:
        assert finish[machine] <= start
        finish[machine] = start + duration
    assert max(finish) == 1783 and max(loads) == 1774

    def retained_path(released):
        by_job, by_machine = [0] * jobs, [0] * machines
        for _, job, machine, duration in operations:
            earliest = by_job[job]
            if machine not in released:
                earliest = max(earliest, by_machine[machine])
            by_job[job] = by_machine[machine] = earliest + duration
        return max(by_job)

    assert all(retained_path({m}) == 1783 for m in range(machines))
    survivors = {}
    for pair in combinations(range(machines), 2):
        bound = retained_path(pair)
        if bound < 1783:
            survivors[pair] = bound
    assert survivors == {(3,5):1782, (3,11):1782, (4,10):1781,
                         (5,10):1782, (6,10):1782, (10,11):1779}
    print("Valid 1783 schedule. All 15 single-machine relaxations retain 1783. Six of 105 pairs survive.")


if __name__ == "__main__":
    main()
