#!/usr/bin/env python3
"""Check a ta32js witness as explicit intervals, independently of graph decoding."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys


DIRECTORY = Path(__file__).resolve().parent
OBJECTIVE = "https://github.com/ScheduleOpt/benchmarks/blob/main/jobshop/README.md#best-known-solutions"


def read_instance(path=DIRECTORY / "ta32.txt"):
    lines = path.read_text().splitlines()
    job_count, machine_count = map(int, lines[0].split())
    if (job_count, machine_count) != (30, 15) or len(lines) != job_count + 1:
        raise ValueError("unexpected ta32js dimensions")
    jobs = []
    for line in lines[1:]:
        row = list(map(int, line.split()))
        operations = list(zip(row[::2], row[1::2]))
        if (
            len(row) != 2 * machine_count
            or {machine for machine, _ in operations} != set(range(machine_count))
            or any(duration <= 0 for _, duration in operations)
        ):
            raise ValueError("invalid operation chain")
        jobs.append(operations)
    return jobs, machine_count


def verify(witness, instance_path=DIRECTORY / "ta32.txt"):
    jobs, machine_count = read_instance(instance_path)
    if not isinstance(witness, dict) or witness.get("instance") != "ta32js":
        raise ValueError("expected ta32js certificate")
    starts = witness.get("starts")
    if not isinstance(starts, list) or len(starts) != len(jobs):
        raise ValueError("wrong number of start-time rows")
    by_machine = [[] for _ in range(machine_count)]
    precedence_checks = 0
    for job, (operations, times) in enumerate(zip(jobs, starts)):
        if not isinstance(times, list) or len(times) != len(operations):
            raise ValueError(f"wrong number of times for job {job}")
        previous_end = None
        for step, ((machine, duration), start) in enumerate(zip(operations, times)):
            if type(start) is not int or start < 0:
                raise ValueError(f"invalid start at job {job} step {step}")
            if previous_end is not None:
                precedence_checks += 1
                if start < previous_end:
                    raise ValueError(f"job precedence violated at job {job} step {step}")
            previous_end = start + duration
            by_machine[machine].append((start, previous_end, job, duration))
    pair_checks = 0
    for machine, operations in enumerate(by_machine):
        for left, right in combinations(operations, 2):
            pair_checks += 1
            if left[0] < right[1] and right[0] < left[1]:
                raise ValueError(f"machine {machine} conflict between jobs {left[2]} and {right[2]}")
    workloads = [sum(duration for _, _, _, duration in row) for row in by_machine]
    lower = max(workloads)
    upper = max(end for row in by_machine for _, end, _, _ in row)
    if type(witness.get("makespan")) is not int or witness["makespan"] != upper:
        raise ValueError(f"claimed makespan differs from maximum finish {upper}")
    return {
        "instance": "ta32js",
        "operations": sum(map(len, jobs)),
        "job_precedence_checks": precedence_checks,
        "machine_pair_checks": pair_checks,
        "machine_workloads": workloads,
        "bottleneck_machines_zero_indexed": [i for i, load in enumerate(workloads) if load == lower],
        "lower": lower,
        "upper": upper,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--witness", type=Path)
    mode.add_argument("--xfactor", action="store_true")
    args = parser.parse_args()
    if args.witness is not None:
        try:
            print(json.dumps(verify(json.loads(args.witness.read_text())), indent=2))
        except (OSError, ValueError) as error:
            print(str(error), file=sys.stderr)
            return 1
        return 0
    try:
        packet = json.load(sys.stdin)
        if packet.get("objective") != OBJECTIVE:
            raise ValueError("objective does not match the pinned ScheduleOpt link")
        witness = packet["response"]["certificate"]
        result = verify(witness)
    except (KeyError, OSError, ValueError) as error:
        print(json.dumps({"status": "unresolved", "detail": str(error)}))
        return 0
    lower, upper = result["lower"], result["upper"]
    print(json.dumps({
        "status": "partial",
        "detail": f"Checked {result['operations']} operations, "
                  f"{result['job_precedence_checks']} job edges and "
                  f"{result['machine_pair_checks']} same-machine pairs. "
                  "Optimal makespan for the investigated benchmark remains unresolved.",
        "verified_claim": f"For the ta32js instance in the pinned ScheduleOpt source, "
                          f"the minimum makespan is at least {lower} and at most {upper}.",
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
