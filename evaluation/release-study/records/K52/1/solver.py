"""Run python3 solver.py in the study desk; it writes answer.json."""
import itertools
import json
import math
from pathlib import Path


def read(name):
    return json.loads(Path(name).read_text())


def survey(data):
    weights = data["condition_weights"]
    groups = data["groups"]
    # Three 16-bit slices cover all 48 positions in a condition.
    tables = []
    for row in weights:
        slices = []
        for start in range(0, len(row), 16):
            sums = [0]
            for weight in row[start:start + 16]:
                sums += [weight + old for old in sums]
            slices.append(sums)
        tables.append(slices)

    def partial_designs(groups):
        for choices in itertools.product(*(range(len(group)) for group in groups)):
            unions = [0] * len(weights)
            for group, choice in zip(groups, choices):
                for condition, sites in enumerate(group[choice]):
                    for site in sites:
                        unions[condition] |= 1 << site
            yield choices, unions

    left = list(partial_designs(groups[:4]))
    right = list(partial_designs(groups[4:]))
    best = -1
    ties = 0
    histogram = {}
    for prefix, l_masks in left:
        for suffix, r_masks in right:
            scores = []
            for l_mask, r_mask, (low, mid, high) in zip(l_masks, r_masks, tables):
                mask = l_mask | r_mask
                scores.append(low[mask & 65535] + mid[(mask >> 16) & 65535] + high[mask >> 32])
            score = min(scores)
            histogram[score] = histogram.get(score, 0) + 1
            if score > best:
                best, ties, witness = score, 1, prefix + suffix
            elif score == best:
                ties += 1
    assert sum(histogram.values()) == math.prod(map(len, groups))
    assert best == max(histogram) and ties == histogram[best]
    actual = []
    for condition, row in enumerate(weights):
        covered = set()
        for group, choice in zip(groups, witness):
            covered.update(group[choice][condition])
        actual.append(sum(row[i] for i in covered))
    assert min(actual) == best
    print("Survey", sum(histogram.values()), "condition scores", actual, "top bins", sorted(histogram.items())[-3:])
    return dict(choice=list(witness), guarantee=best, optimal_designs=ties)


def census(data, bulletin, receipt):
    total = data["total"]
    n = len(data["quantities"])
    response = data["response"]
    readings = data["readings"]
    changed = bulletin["reading_index_zero_based"]
    old = readings[changed]["interval"]
    corrected = bulletin["replacement_interval"]

    def dot(u, v):
        return sum(a * b for a, b in zip(u, v))

    def compositions(remaining, slots):
        if slots == 1:
            yield (remaining,)
            return
        for first in range(remaining + 1):
            for tail in compositions(remaining - first, slots - 1):
                yield (first,) + tail

    constraints = [(r["coefficients"], *r["interval"]) for i, r in enumerate(readings) if i != changed]
    changed_coefficients = readings[changed]["coefficients"]

    def passes(x, bounds):
        return (len(x) == n and sum(x) == total and all(i >= 0 for i in x)
                and all(lo <= dot(x, c) <= hi for c, lo, hi in constraints)
                and bounds[0] <= dot(x, changed_coefficients) <= bounds[1])

    previous_scores, updated_scores = [], []
    visited = 0
    for x in compositions(total, n):
        visited += 1
        if any(not lo <= dot(x, c) <= hi for c, lo, hi in constraints):
            continue
        value = dot(x, changed_coefficients)
        if old[0] <= value <= old[1]:
            previous_scores.append(dot(x, response))
        if corrected[0] <= value <= corrected[1]:
            updated_scores.append((dot(x, response), x))
    assert visited == math.comb(total + n - 1, n - 1)
    assert (len(previous_scores), min(previous_scores), max(previous_scores)) == (
        receipt["count"], receipt["minimum"], receipt["maximum"])
    minimum, small = min(updated_scores)
    maximum, large = max(updated_scores)
    assert passes(small, corrected) and passes(large, corrected)
    result = dict(count=len(updated_scores), minimum=minimum, maximum=maximum,
                  min_witness=small, max_witness=large)
    print("Census", visited, "old/updated", len(previous_scores), len(updated_scores))
    for name in ["min", "max"]:
        x = receipt[name + "_witness"]
        assert passes(x, old)
        result["old_" + name + "_feasible"] = passes(x, corrected)
        print("Prior", name, "measurements", [dot(x, r["coefficients"]) for r in readings])
    for name, x in [("min", small), ("max", large)]:
        print("Updated", name, "measurements", [dot(x, r["coefficients"]) for r in readings])
    return result


if __name__ == "__main__":
    output = dict(array=survey(read("array.json")),
                  calibration=census(read("prior-data.json"), read("service-bulletin.json"),
                                     read("prior-receipt.json")))
    Path("answer.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output))
