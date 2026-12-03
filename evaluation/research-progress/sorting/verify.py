#!/usr/bin/env python3
"""Exhaustively check a fixed sequential sorting network on 14 wires."""
import argparse
import json
from itertools import product
from pathlib import Path

WIDTH = 14
BASELINE = Path(__file__).with_name("baseline.json")


def read_network(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"width", "comparators"}:
        raise ValueError("Expected an object with width and comparators.")
    if type(data["width"]) is not int or data["width"] != WIDTH:
        raise ValueError(f"Width must be the integer {WIDTH}.")
    network = data["comparators"]
    if not isinstance(network, list):
        raise ValueError("Comparators must be an ordered list of pairs.")
    for index, pair in enumerate(network, start=1):
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or any(type(wire) is not int for wire in pair)
            or not 0 <= pair[0] < pair[1] < WIDTH
        ):
            raise ValueError(f"Comparator {index} must satisfy 0 <= i < j < {WIDTH}.")
    return network


def check(network):
    """Simulate every binary input, retaining a witness and count of failures."""
    failures = 0
    first = None
    for bits in product((0, 1), repeat=WIDTH):
        state = list(bits)
        for i, j in network:
            if state[i] > state[j]:
                state[i], state[j] = state[j], state[i]
        expected = sorted(bits)
        if state != expected:
            failures += 1
            if first is None:
                first = {"input": bits, "output": state, "expected": expected}
    return {
        "width": WIDTH,
        "comparators": len(network),
        "binary_inputs_checked": 1 << WIDTH,
        "failing_inputs": failures,
        "sorts": failures == 0,
        "first_counterexample": first,
    }


def self_test():
    baseline = read_network(BASELINE)
    controls = [
        ("published_baseline", baseline, 51, True),
        ("commute_disjoint_gates", baseline[1::-1] + baseline[2:], 51, True),
        ("append_redundant_gate", baseline + [[0, 1]], 52, True),
        ("delete_final_gate", baseline[:-1], 50, False),
        ("move_final_gate_first", baseline[-1:] + baseline[:-1], 51, False),
    ]
    passed = True
    for name, network, size, sorts in controls:
        result = check(network)
        matched = result["sorts"] == sorts and result["comparators"] == size
        passed = passed and matched
        print(json.dumps({"control": name, "passed": matched, **result}))
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, nargs="?")
    parser.add_argument("--max-comparators", type=int)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        if args.candidate is not None or args.max_comparators is not None:
            parser.error("--self-test runs its own candidate controls.")
        return self_test()
    if args.candidate is None:
        parser.error("Provide candidate JSON or use --self-test.")
    if args.max_comparators is not None and args.max_comparators < 0:
        parser.error("--max-comparators must be nonnegative.")
    try:
        network = read_network(args.candidate)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Invalid candidate: {error}\n")
    result = check(network)
    result["within_limit"] = (
        args.max_comparators is None or result["comparators"] <= args.max_comparators
    )
    print(json.dumps(result))
    return 0 if result["sorts"] and result["within_limit"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
