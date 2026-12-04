#!/usr/bin/env python3
"""Reproduce the published witness, the bounded search and its negative controls."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from restrictions import analyze
from search import Shop
from verify import verify


HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def rejected(mutant, expected_error):
    try:
        verify(mutant)
    except ValueError as error:
        require(str(error).startswith(expected_error), f"unexpected failure: {error}")
        return str(error)
    raise RuntimeError(f"accepted invalid certificate: {expected_error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="skip the 95,250-candidate search")
    args = parser.parse_args()
    begin = perf_counter()
    instance = HERE / "ta32.txt"
    require(sha256(instance.read_bytes()).hexdigest() ==
            "2f51a55a21922c37c643aaa3a78fa4910782b77c46d7ff81818c2ac47d4f3732",
            "unexpected instance fixture")
    witness = json.loads((HERE / "witness.json").read_text())
    valid = verify(witness)
    require((valid["lower"], valid["upper"]) == (1774, 1783), "unexpected interval")
    require((valid["operations"], valid["job_precedence_checks"], valid["machine_pair_checks"])
            == (450, 420, 6525), "incomplete schedule check")

    shop = Shop(instance)
    orders = shop.orders_from_witness(witness)
    require(shop.witness(orders) == witness, "published schedule disagrees with longest-path decoder")
    overlap = deepcopy(witness)
    overlap["starts"][0][2] = 110
    job_order = deepcopy(witness)
    job_order["starts"][0][1] = 49
    false_makespan = {**witness, "makespan": 1782}
    negative_controls = [
        rejected(overlap, "machine 10 conflict"),
        rejected(job_order, "job precedence violated"),
        rejected(false_makespan, "claimed makespan differs"),
    ]

    restriction = analyze(witness)
    expected_pairs = [
        ([3, 5], 1782), ([3, 11], 1782), ([4, 10], 1781),
        ([5, 10], 1782), ([6, 10], 1782), ([10, 11], 1779),
    ]
    require(restriction["target"] == 1782, "wrong restriction threshold")
    require(restriction["only_one_machine_changes"] == {"tested": 15, "survivors": []},
            "single-machine result diverged")
    expected_survivors = [
        {"machines": pair, "relaxed_floor": floor} for pair, floor in expected_pairs
    ]
    require(restriction["only_two_machines_change"] == {"tested": 105, "survivors": expected_survivors},
            "two-machine result diverged")
    result = {"interval": valid, "negative_controls": negative_controls, "restriction": restriction}
    if not args.quick:
        search_start = perf_counter()
        search, best = shop.search(orders, 2)
        expected_search = {
            "center_makespan": 1783,
            "depth": 2,
            "candidates": 95250,
            "acyclic": 94786,
            "cyclic": 464,
            "ties": 1351,
            "strict_improvements": 0,
            "best_makespan": 1783,
            "best_improving_moves": [],
        }
        require(search == expected_search and best == witness, "two-swap search diverged")
        search["seconds_on_this_run"] = round(perf_counter() - search_start, 3)
        result["search"] = search
    result["seconds_on_this_replay"] = round(perf_counter() - begin, 3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
