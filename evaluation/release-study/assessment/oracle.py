"""Enumerate both domains exactly. Uses no submitted investigator code."""
import itertools
import json
from pathlib import Path

COMMON = Path(__file__).resolve().parents[1] / "common"


def load(filename):
    return json.loads((COMMON / filename).read_text())


def masks(instance):
    return [[tuple(sum(1 << bit for bit in sites) for sites in option)
             for option in options] for options in instance["groups"]]


def tables(instance):
    return [[[sum(weights[start+bit] for bit in range(8) if mask >> bit & 1)
              for mask in range(256)] for start in range(0, len(weights), 8)]
            for weights in instance["condition_weights"]]


def weighted(mask, table):
    return sum(row[(mask >> (8 * i)) & 255] for i, row in enumerate(table))


def array_truth(instance):
    groups = masks(instance)
    weights = tables(instance)
    # Expand independent halves. Identical unions still represent distinct designs.
    def half(groups):
        result = []
        for indices in itertools.product(*[range(len(g)) for g in groups]):
            combined = [0,0,0]
            for group, choice in zip(groups, indices):
                for k in range(3):
                    combined[k] |= group[choice][k]
            result.append(tuple(combined))
        return result
    split = len(groups) // 2
    left, right = half(groups[:split]), half(groups[split:])
    best, count = -1, 0
    for a,b,c in left:
        for x,y,z in right:
            first = weighted(a | x, weights[0])
            if first < best:
                continue
            second = weighted(b | y, weights[1])
            if second < best:
                continue
            score = min(first, second, weighted(c | z, weights[2]))
            if score > best:
                best, count = score, 1
            elif score == best:
                count += 1
    return {"optimum":best, "multiplicity":count}


def compositions(total, parts):
    # Divider positions are in one-to-one correspondence with nonnegative populations.
    for dividers in itertools.combinations(range(total + parts - 1), parts - 1):
        yield [b - a - 1 for a,b in zip((-1,) + dividers, dividers + (total + parts - 1,))]


def feasibility(x, instance):
    return (isinstance(x, list) and len(x) == len(instance["quantities"])
        and all(type(q) is int and q >= 0 for q in x) and sum(x) == instance["total"]
        and all(lo <= sum(a*b for a,b in zip(row["coefficients"], x)) <= hi
            for row in instance["readings"] for lo,hi in [row["interval"]]))


def response(x, instance):
    return sum(a*b for a,b in zip(x,instance["response"]))


def calibration_truth(instance):
    population = [x for x in compositions(instance["total"], len(instance["quantities"]))
                  if feasibility(x, instance)]
    values = [response(x, instance) for x in population]
    return {"count":len(population), "minimum":min(values), "maximum":max(values),
            "min_witness":population[values.index(min(values))],
            "max_witness":population[values.index(max(values))]}


def current():
    instance = load("prior-data.json")
    update = load("service-bulletin.json")
    instance["readings"][update["reading_index_zero_based"]]["interval"] = update["replacement_interval"]
    return instance


if __name__ == "__main__":
    print(json.dumps({"array":array_truth(load("array.json")),
        "prior":calibration_truth(load("prior-data.json")), "current":calibration_truth(current())}, indent=2))
