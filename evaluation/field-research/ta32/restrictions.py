#!/usr/bin/env python3
"""Bound changes to one or two machine sequences by removing their arcs."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from verify import OBJECTIVE, read_instance, verify


def propagated_horizon(durations, edges):
    # Repeat lower-bound relaxation until every retained arc is satisfied.
    start = [0] * len(durations)
    for _ in durations:
        changed = False
        for earlier, later in edges:
            finish = start[earlier] + durations[earlier]
            if finish > start[later]:
                start[later] = finish
                changed = True
        if not changed:
            return max(a + b for a, b in zip(start, durations))
    raise ValueError("a retained precedence graph has a cycle")


def analyze(witness):
    center = verify(witness)["upper"]
    jobs, machine_count = read_instance()
    durations = [p for row in jobs for _, p in row]
    job_edges = []
    machine_slots = [[] for _ in range(machine_count)]
    offset = 0
    for chain, start_times in zip(jobs, witness["starts"]):
        for step, ((machine, _), start) in enumerate(zip(chain, start_times)):
            operation = offset + step
            machine_slots[machine].append((start, operation))
            if step:
                job_edges.append((operation - 1, operation))
        offset += len(chain)
    machine_edges = []
    for row in machine_slots:
        ordered = [operation for _, operation in sorted(row)]
        machine_edges.append(list(zip(ordered, ordered[1:])))

    results = {}
    for size in (1, 2):
        tested = 0
        survivors = []
        for free_order in combinations(range(machine_count), size):
            edges = job_edges + [
                edge
                for machine, row in enumerate(machine_edges)
                if machine not in free_order
                for edge in row
            ]
            lower_bound = propagated_horizon(durations, edges)
            tested += 1
            if lower_bound < center:
                survivors.append({"machines": list(free_order), "relaxed_floor": lower_bound})
        results[str(size)] = {"tested": tested, "survivors": survivors}
    return {
        "target": center - 1,
        "only_one_machine_changes": results["1"],
        "only_two_machines_change": results["2"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--witness", type=Path)
    group.add_argument("--xfactor", action="store_true")
    args = parser.parse_args()
    if args.witness is not None:
        begin = perf_counter()
        result = analyze(json.loads(args.witness.read_text()))
        result["seconds_on_this_run"] = round(perf_counter() - begin, 3)
        print(json.dumps(result, indent=2))
        return
    try:
        packet = json.load(sys.stdin)
        if packet.get("objective") != OBJECTIVE:
            raise ValueError("objective does not match the pinned ScheduleOpt link")
        cert = packet["response"]["certificate"]
        witness = cert["schedule"]
        result = analyze(witness)
        if cert["restriction"] != result:
            raise ValueError("certificate disagrees with the retained precedence lower bounds")
    except (KeyError, OSError, ValueError) as error:
        print(json.dumps({"status": "unresolved", "detail": str(error)}))
        return
    one = result["only_one_machine_changes"]
    two = result["only_two_machines_change"]
    pairs = two["survivors"]
    # This verifier certifies only the named result relative to its witness.
    if result["target"] != 1782 or one["survivors"] or len(pairs) != 6:
        print(json.dumps({"status": "unresolved", "detail": "restricted claim has a different scope"}))
        return
    named_pairs = ", ".join(f"({x['machines'][0]},{x['machines'][1]})>= {x['relaxed_floor']}" for x in pairs)
    print(json.dumps({
        "status": "verified",
        "detail": "Checked retained job and machine order arcs for every one-machine and two-machine subset. "
                  "Surviving pairs pass a necessary relaxation only.",
        "verified_claim": "On ta32js, any schedule improving this 1783 witness while changing at most two "
                          "machine sequences must change exactly one of these zero-indexed pairs, with "
                          f"the listed retained-arc makespan floors: {named_pairs}. "
                          "The unrestricted optimum remains open.",
    }))


if __name__ == "__main__":
    main()
