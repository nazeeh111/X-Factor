"""Cross-check answer.json using set-based survey bounds and stars-and-bars."""
from itertools import combinations
import json
from pathlib import Path


def load(name):
    return json.loads(Path(name + ".json").read_text())


def verify_survey(answer):
    data = load("array")
    weights, groups = data["condition_weights"], data["groups"]
    groups = [[tuple(map(frozenset, alt)) for alt in group] for group in groups]
    candidates = []
    empty = tuple(frozenset() for _ in weights)
    suffix = [empty] * (len(groups) + 1)
    for i in reversed(range(len(groups))):
        suffix[i] = tuple(suffix[i + 1][s].union(*(alt[s] for alt in groups[i]))
                          for s in range(len(weights)))

    def visit(i, choice, covered):
        # Even installing every remaining alternative cannot exceed this bound.
        bound = min(sum(row[j] for j in covered[s] | suffix[i][s])
                    for s, row in enumerate(weights))
        if bound < answer["guarantee"]:
            return
        if i == len(groups):
            candidates.append((choice, bound))
            return
        for k, alt in enumerate(groups[i]):
            visit(i + 1, choice + (k,), tuple(a | b for a, b in zip(alt, covered)))

    visit(0, (), empty)
    assert len(candidates) == answer["optimal_designs"]
    assert all(score == answer["guarantee"] for _, score in candidates)
    assert (tuple(answer["choice"]), answer["guarantee"]) in candidates
    print("Designs reaching the claimed guarantee", candidates)


def verify_census(answer):
    data = load("prior-data")
    change = load("service-bulletin")
    data["readings"][change["reading_index_zero_based"]]["interval"] = change["replacement_interval"]
    n = len(data["quantities"])
    last = data["total"] + n - 1
    distribution = {}
    observed = set()
    for separators in combinations(range(last), n - 1):
        ends = (-1,) + separators + (last,)
        x = tuple(b - a - 1 for a, b in zip(ends, ends[1:]))
        for row in data["readings"]:
            lo, hi = row["interval"]
            value = sum(a * b for a, b in zip(row["coefficients"], x))
            if not lo <= value <= hi:
                break
        else:
            value = sum(a * b for a, b in zip(data["response"], x))
            distribution[value] = distribution.get(value, 0) + 1
            observed.add((x, value))
    assert sum(distribution.values()) == answer["count"]
    assert min(distribution) == answer["minimum"] and max(distribution) == answer["maximum"]
    assert (tuple(answer["min_witness"]), answer["minimum"]) in observed
    assert (tuple(answer["max_witness"]), answer["maximum"]) in observed
    print("Numbers attaining census endpoints", distribution[min(distribution)], distribution[max(distribution)])


if __name__ == "__main__":
    answer = load("answer")
    verify_survey(answer["array"])
    verify_census(answer["calibration"])
