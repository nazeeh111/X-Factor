"""Exact reference by enumerating attainable per-state path-cost vectors."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import permutations, product
import json

COSTS = (1, 2, 2, 3, 4)
WEIGHTS = (8, 7, 13, 3, 13, 14, 8)
LABELS = "BBCACBC"
ROWS = ("00100", "01101", "11111", "11011", "00000", "11101", "01000")
STATES = tuple(range(len(ROWS)))


def pure(states):
    return len({LABELS[state] for state in states}) == 1


@cache
def vectors(states):
    if pure(states):
        return {tuple(0 for _ in states)}
    result = set()
    for test, cost in enumerate(COSTS):
        left = tuple(state for state in states if ROWS[state][test] == "0")
        right = tuple(state for state in states if ROWS[state][test] == "1")
        if left and right:
            for a, b in product(vectors(left), vectors(right)):
                costs = dict(zip(left + right, a + b))
                result.add(tuple(cost + costs[state] for state in states))
    return result


def fixed(order):
    out = []
    for state in STATES:
        possible = STATES
        cost = 0
        for test in order:
            cost += COSTS[test]
            possible = tuple(i for i in possible if ROWS[i][test] == ROWS[state][test])
            if pure(possible):
                break
        else:
            assert pure(possible)
        out.append(cost)
    return tuple(out)


def score(vector):
    return sum(w * c for w, c in zip(WEIGHTS, vector))


def summarize(collection):
    optimum = min(map(score, collection))
    return {
        "weighted_cost": optimum,
        "expectation": str(Fraction(optimum, sum(WEIGHTS))),
        "optimal_vectors": sorted({vector for vector in collection if score(vector) == optimum}),
        "possible_optimal_worst_costs": sorted({max(v) for v in collection if score(v) == optimum}),
    }


def main():
    adaptive = vectors(STATES)
    fixed_feasible = [(order, vector) for order in permutations(range(len(COSTS)))
                      if max(vector := fixed(order)) <= 5]
    fixed_cap = summarize([vector for _, vector in fixed_feasible])
    fixed_cap["optimal_orders"] = [tuple(test + 1 for test in order)
                                  for order, vector in fixed_feasible
                                  if score(vector) == fixed_cap["weighted_cost"]]
    fixed_cap["feasible_permutations"] = len(fixed_feasible)
    result = {
        "adaptive_cap_5": summarize([vector for vector in adaptive if max(vector) <= 5]),
        "adaptive_uncapped": summarize(adaptive),
        "fixed_cap_5": fixed_cap,
        "adaptive_vectors_by_worst_cost": dict(sorted(Counter(map(max, adaptive)).items())),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
