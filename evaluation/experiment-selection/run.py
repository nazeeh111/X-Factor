"""Replay the frozen experiment-selection comparison with the standard library."""
import json
import platform
import sys
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from statistics import median
from time import perf_counter_ns


def sign(value):
    return (value > 0) - (value < 0)


def fixtures():
    intervals = [(left, right) for left in range(3) for right in range(left + 1, 4)]
    resistors = list(product((100, 200, 300), repeat=3))
    yield "resistor_ladder", resistors, intervals, [
        tuple(sum(values[left:right]) for left, right in intervals)
        for values in resistors
    ], 3

    pans = []
    for size in range(1, 4):
        for left, right in combinations(combinations(range(1, 8), size), 2):
            if not set(left).intersection(right):
                pans.append((left, right))
    objects = list(product(range(1, 8), (-1, 1)))
    yield "counterfeit_weight", objects, pans, [
        tuple(delta * (int(position in left) - int(position in right))
              for left, right in pans)
        for position, delta in objects
    ], 3

    displacements = [value / 2 for value in range(-4, 5)]
    springs = list(product(range(1, 5), range(-2, 3)))
    yield "spring_calibration", springs, displacements, [
        tuple(sign(slope * displacement + preload) for displacement in displacements)
        for slope, preload in springs
    ], 5


def group_rows(rows):
    buckets = {}
    for index, row in enumerate(rows):
        buckets.setdefault(row, []).append(index)
    return tuple(buckets), list(buckets.values())


def tuple_partitions(rows, classes, experiment):
    buckets = defaultdict(list)
    for index in classes:
        buckets[rows[index][experiment]].append(index)
    return tuple(map(tuple, buckets.values()))


def lower_bound(size, capacity, budget):
    return (size + capacity ** budget - 1) // capacity ** budget


def tuple_policy(original_rows, greedy=False):
    rows, groups = group_rows(original_rows)
    experiments = range(len(rows[0]))
    capacity = max(len({row[experiment] for row in rows}) for experiment in experiments)

    @cache
    def solve(classes, budget):
        size = len(classes)
        best = size, None
        if budget == 0 or size == 1:
            return best
        limit = lower_bound(size, capacity, budget)
        for experiment in experiments:
            children = tuple_partitions(rows, classes, experiment)
            if len(children) == 1:
                continue
            value = max(len(child) if greedy else solve(child, budget - 1)[0]
                        for child in children)
            if value < best[0]:
                best = value, experiment
            if not greedy and value == limit:
                break
        return best

    return groups, lambda classes, budget: solve(tuple(classes), budget)


def mask_policy(original_rows):
    rows, groups = group_rows(original_rows)
    partitions = []
    for column in zip(*rows):
        masks = defaultdict(int)
        for index, response in enumerate(column):
            masks[response] |= 1 << index
        partitions.append(tuple(masks.values()))
    capacity = max(map(len, partitions))

    @cache
    def solve(state, budget):
        size = state.bit_count()
        best = size, None
        if budget == 0 or size == 1:
            return best
        limit = lower_bound(size, capacity, budget)
        seen = set()
        for experiment, masks in enumerate(partitions):
            children = tuple(sorted(mask & state for mask in masks if mask & state))
            if len(children) == 1 or children in seen:
                continue
            seen.add(children)
            value = max(solve(child, budget - 1)[0] for child in children)
            if value < best[0]:
                best = value, experiment
            if value == limit:
                break
        return best

    return groups, lambda classes, budget: solve(sum(1 << index for index in classes), budget)


def oracle(original_rows, max_budget):
    # Pairwise intersection of response equivalences from the original columns.
    groups = [set(range(len(original_rows)))]
    for column in zip(*original_rows):
        groups = [subset & {i for i, item in enumerate(column) if item == value}
                  for value in set(column) for subset in groups]
        groups = [subset for subset in groups if subset]
    representatives = frozenset(map(min, groups))
    outcome_sets = [
        tuple(frozenset(i for i, item in enumerate(column) if item == value)
              for value in set(column))
        for column in zip(*original_rows)
    ]

    def feasible_after(surviving, budget, threshold, outcomes):
        children = [surviving & outcome for outcome in outcomes]
        return surviving not in children and all(
            feasible(child, budget - 1, threshold) for child in children
        )

    @cache
    def feasible(surviving, budget, threshold):
        if len(surviving) <= threshold:
            return True
        if budget == 0:
            return False
        return any(feasible_after(surviving, budget, threshold, outcomes)
                   for outcomes in outcome_sets)

    values = []
    first = []
    for budget in range(max_budget + 1):
        low, high = 1, len(groups)
        while low < high:
            target = (low + high) // 2
            if feasible(representatives, budget, target):
                high = target
            else:
                low = target + 1
        values.append(low)
        choice = None
        if low < len(groups):
            choice = next(index for index, outcomes in enumerate(outcome_sets)
                          if feasible_after(representatives, budget, low, outcomes))
        first.append(choice)
    return values, first, {frozenset(group) for group in groups}


def replay(rows, groups, policy, budget):
    def walk(original_classes, left):
        if left == 0 or len(original_classes) == 1:
            return len(original_classes), 0
        _, experiment = policy(sorted(original_classes), left)
        if experiment is None:
            return len(original_classes), 0
        responses = {rows[groups[index][0]][experiment] for index in original_classes}
        assert len(responses) > 1
        child_results = [
            walk({index for index in original_classes
                  if rows[groups[index][0]][experiment] == response}, left - 1)
            for response in responses
        ]
        return max(worst for worst, _ in child_results), 1 + max(
            depth for _, depth in child_results
        )

    return walk(set(range(len(groups))), budget)


def evaluate(rows, max_budget):
    expected, expected_first, oracle_groups = oracle(rows, max_budget)
    methods = {"greedy": lambda rows: tuple_policy(rows, greedy=True),
               "direct": tuple_policy, "aid": mask_policy}
    results = {}
    for name, method in methods.items():
        groups, policy = method(rows)
        assert {frozenset(group) for group in groups} == oracle_groups
        records = []
        for budget, optimum in enumerate(expected):
            predicted, experiment = policy(range(len(groups)), budget)
            worst, depth = replay(rows, groups, policy, budget)
            assert optimum <= worst
            assert depth <= budget
            if name != "greedy":
                assert worst == predicted == optimum, (budget, worst, predicted, optimum)
                assert experiment == expected_first[budget]
            records.append({"worst": worst, "first": experiment, "depth": depth})
        results[name] = records
    samples = {name: [] for name in ("direct", "aid")}
    for repetition in range(7):
        keys = ("direct", "aid") if repetition % 2 == 0 else ("aid", "direct")
        for name in keys:
            start = perf_counter_ns()
            groups, policy = methods[name](rows)
            for budget in range(max_budget + 1):
                policy(range(len(groups)), budget)
            samples[name].append(perf_counter_ns() - start)
    return {
        "groups": group_rows(rows)[1], "oracle": expected, "oracle_first": expected_first,
        "methods": results,
        "samples_ns": samples, "median_ns": {key: int(median(values))
                                              for key, values in samples.items()},
        "aid_pair_wins": sum(aid < direct for aid, direct in
                             zip(samples["aid"], samples["direct"])),
    }


def main():
    report = {"python": sys.version.split()[0], "platform": platform.platform(), "fixtures": {}}
    for name, hypotheses, experiments, rows, max_budget in fixtures():
        report["fixtures"][name] = {
            "hypotheses": hypotheses, "experiment_count": len(experiments),
            **evaluate(rows, max_budget),
        }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
