#!/usr/bin/env python3
"""Decode machine orders by weighted DAG and exhaust the two-reversal neighborhood."""
import argparse
from collections import deque
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent


class Shop:
    def __init__(self, instance):
        rows = [list(map(int, line.split())) for line in instance.read_text().splitlines()]
        self.jobs, self.machines = rows[0]
        self.size = self.jobs * self.machines
        self.duration = [p for row in rows[1:] for p in row[1::2]]
        self.machine = [m for row in rows[1:] for m in row[::2]]
        self.operation = {
            (op // self.machines, m): op for op, m in enumerate(self.machine)
        }
        self.base_indegree = [int(i % self.machines != 0) for i in range(self.size)]
        self.next_in_job = [
            i + 1 if i % self.machines != self.machines - 1 else -1
            for i in range(self.size)
        ]

    def decode(self, orders):
        if (len(orders) != self.machines or
            any(sorted(row) != list(range(self.jobs)) for row in orders)):
            raise ValueError("each machine order must be a permutation of all jobs")
        machine_operations = [
            [self.operation[job, m] for job in row] for m, row in enumerate(orders)
        ]
        result = self.longest_paths(machine_operations, include_starts=True)
        if result is None:
            raise ValueError("machine orders create a positive-duration precedence cycle")
        return result

    def longest_paths(self, machine_operations, *, include_starts=False):
        # Directed job and machine arcs carry the duration of the source operation.
        degree = self.base_indegree.copy()
        next_machine = [-1] * self.size
        for row in machine_operations:
            for first, second in zip(row, row[1:]):
                next_machine[first] = second
                degree[second] += 1
        ready = deque(i for i, d in enumerate(degree) if d == 0)
        starts = [0] * self.size
        visited = 0
        horizon = 0
        while ready:
            op = ready.popleft()
            visited += 1
            end = starts[op] + self.duration[op]
            horizon = max(horizon, end)
            for successor in (self.next_in_job[op], next_machine[op]):
                if successor == -1:
                    continue
                starts[successor] = max(starts[successor], end)
                degree[successor] -= 1
                if degree[successor] == 0:
                    ready.append(successor)
        if visited != self.size:
            return None
        return (horizon, starts) if include_starts else horizon

    def orders_from_witness(self, witness):
        starts = [start for row in witness["starts"] for start in row]
        return [
            sorted(range(self.jobs), key=lambda job: starts[self.operation[job, machine]])
            for machine in range(self.machines)
        ]

    def witness(self, orders):
        makespan, starts = self.decode(orders)
        return {"instance": "ta32js", "makespan": makespan, "starts": [
            starts[offset:offset + self.machines]
            for offset in range(0, self.size, self.machines)
        ]}

    def search(self, orders, depth):
        original = [[self.operation[job, m] for job in row] for m, row in enumerate(orders)]
        center = self.longest_paths(original)
        if center is None:
            raise ValueError("search center has a precedence cycle")
        moves = [(m, i) for m in range(self.machines) for i in range(self.jobs - 1)]
        result = {
            "center_makespan": center,
            "depth": depth,
            "candidates": 0,
            "acyclic": 0,
            "cyclic": 0,
            "ties": 0,
            "strict_improvements": 0,
            "best_makespan": center,
            "best_improving_moves": [],
        }
        best = [row.copy() for row in orders]
        current = [row.copy() for row in original]

        def swap(move):
            machine, index = move
            row = current[machine]
            row[index], row[index + 1] = row[index + 1], row[index]

        def test(change):
            result["candidates"] += 1
            horizon = self.longest_paths(current)
            if horizon is None:
                result["cyclic"] += 1
                return
            result["acyclic"] += 1
            if horizon == center:
                result["ties"] += 1
            if horizon < center:
                result["strict_improvements"] += 1
            if horizon < result["best_makespan"]:
                result["best_makespan"] = horizon
                result["best_improving_moves"] = change
                best[:] = [[op // self.machines for op in row] for row in current]

        for move in moves:
            swap(move)
            test([move])
            swap(move)
        if depth == 2:
            for first, second in combinations(moves, 2):
                swap(first)
                swap(second)
                test([first, second])
                if first[0] == second[0] and second[1] == first[1] + 1:
                    # Only overlapping swaps on one machine do not commute.
                    swap(second)
                    swap(first)
                    swap(second)
                    swap(first)
                    test([second, first])
                    swap(first)
                    swap(second)
                else:
                    swap(second)
                    swap(first)
        return result, self.witness(best)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", type=Path, default=HERE / "ta32.txt")
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--machine-order", type=Path)
    input_group.add_argument("--witness", type=Path)
    parser.add_argument("--depth", type=int, choices=[0, 1, 2], default=0)
    parser.add_argument("--output-witness", type=Path)
    args = parser.parse_args()

    shop = Shop(args.instance)
    if args.machine_order:
        orders = [list(map(int, line.split())) for line in args.machine_order.read_text().splitlines()]
    else:
        orders = shop.orders_from_witness(json.loads(args.witness.read_text()))
    if args.depth:
        start = perf_counter()
        result, witness = shop.search(orders, args.depth)
        result["seconds_on_this_run"] = round(perf_counter() - start, 3)
        print(json.dumps(result, indent=2))
    else:
        witness = shop.witness(orders)
        print(json.dumps({"makespan": witness["makespan"], "operations": shop.size}))
    if args.output_witness:
        args.output_witness.write_text(json.dumps(witness, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
