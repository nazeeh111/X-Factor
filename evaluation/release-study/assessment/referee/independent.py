"""Recompute the two finite references from a directory containing the JSON inputs."""

import argparse
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path


def half_designs(groups, nconditions):
    """Yield every index tuple in these groups and its condition-wise unions."""
    for choice in product(*(range(len(group)) for group in groups)):
        masks = [0] * nconditions
        for group, index in zip(groups, choice):
            for condition, mask in enumerate(group[index]):
                masks[condition] |= mask
        yield choice, masks


def site_mask(sites):
    mask = 0
    for site in sites:
        mask |= 1 << site
    return mask


def weight_table(weights):
    """Build byte-wise lookup tables, one for each block of eight sites."""
    tables = []
    for start in range(0, len(weights), 8):
        block = weights[start:start + 8]
        tables.append([sum(w for i, w in enumerate(block) if mask & (1 << i))
                       for mask in range(256)])
    return tables


def score_mask(mask, tables):
    score = 0
    for table in tables:
        score += table[mask & 255]
        mask >>= 8
    return score


def array_result(data):
    weights = data["condition_weights"]
    nconditions = len(weights)
    groups = [[[site_mask(sites) for sites in option] for option in group]
              for group in data["groups"]]
    middle = len(groups) // 2
    tables = [weight_table(row) for row in weights]
    right = list(half_designs(groups[middle:], nconditions))
    best = None
    winners = []
    visited = 0
    for first, left_masks in half_designs(groups[:middle], nconditions):
        for last, right_masks in right:
            visited += 1
            worst = None
            for i, table in enumerate(tables):
                score = score_mask(left_masks[i] | right_masks[i], table)
                if best is not None and score < best:
                    break
                if worst is None or score < worst:
                    worst = score
            else:
                if best is None or worst > best:
                    best = worst
                    winners = []
                winners.append(first + last)
    assert visited == prod(map(len, groups))
    # Direct set unions independently rescore every reported maximizing design.
    condition_scores = []
    for choice in winners:
        scores = []
        for condition, row in enumerate(weights):
            sites = set()
            for group, index in zip(data["groups"], choice):
                sites.update(group[index][condition])
            scores.append(sum(row[site] for site in sites))
        assert min(scores) == best
        condition_scores.append(scores)
    return {"choice": winners[0], "guarantee": best,
            "optimal_designs": len(winners), "maximizers": winners,
            "condition_scores": condition_scores, "choices_examined": visited}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def calibration_result(data, bulletin, prior):
    total = data["total"]
    size = len(data["quantities"])
    rows = []
    for i, reading in enumerate(data["readings"]):
        bounds = (bulletin["replacement_interval"]
                  if i == bulletin["reading_index_zero_based"] else reading["interval"])
        rows.append((reading["coefficients"], bounds[0], bounds[1]))

    def feasible(x):
        return (len(x) == size and all(type(v) is int and v >= 0 for v in x)
                and sum(x) == total
                and all(lo <= dot(row, x) <= hi for row, lo, hi in rows))

    stop = total + size - 1
    visited = count = 0
    minimum = maximum = min_witness = max_witness = None
    for bars in combinations(range(stop), size - 1):
        x = tuple(b - a - 1 for a, b in zip((-1,) + bars, bars + (stop,)))
        visited += 1
        if feasible(x):
            count += 1
            value = dot(data["response"], x)
            if minimum is None or value < minimum:
                minimum, min_witness = value, x
            if maximum is None or value > maximum:
                maximum, max_witness = value, x
    assert visited == comb(stop, size - 1)
    return {"count": count, "minimum": minimum, "maximum": maximum,
            "min_witness": min_witness, "max_witness": max_witness,
            "old_min_feasible": feasible(prior["min_witness"]),
            "old_max_feasible": feasible(prior["max_witness"]),
            "old_min_readings": [dot(row, prior["min_witness"]) for row, _, _ in rows],
            "old_max_readings": [dot(row, prior["max_witness"]) for row, _, _ in rows],
            "populations_examined": visited}


def smoke_check():
    # Duplicate site indices and duplicate alternatives still yield two ordered winners.
    example = {"condition_weights": [[2, 3], [3, 2]],
               "groups": [[[[0, 0], [0]], [[0], [0]]], [[[1], [1]]]]}
    result = array_result(example)
    assert (result["guarantee"], result["maximizers"]) == (5, [(0, 0), (1, 0)])
    data = {"total": 2, "quantities": ["a", "b"], "response": [-1, 2],
            "readings": [{"coefficients": [1, 0], "interval": [0, 1]}]}
    bulletin = {"reading_index_zero_based": 0, "replacement_interval": [1, 2]}
    result = calibration_result(data, bulletin, {"min_witness": [1, 1], "max_witness": [0, 2]})
    assert (result["count"], result["minimum"], result["maximum"]) == (2, -2, 1)
    assert result["old_min_feasible"] and not result["old_max_feasible"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_directory", type=Path)
    directory = parser.parse_args().input_directory

    def read(name):
        return json.loads((directory / name).read_text(encoding="utf-8"))

    smoke_check()
    result = {"array": array_result(read("array.json")),
              "calibration": calibration_result(read("prior-data.json"), read("service-bulletin.json"),
                                                read("prior-receipt.json"))}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
