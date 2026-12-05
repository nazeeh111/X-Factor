"""Independent tiny census and direct alternate arithmetic for grader controls."""

import copy
import itertools

from oracle import array_truth, calibration_truth, feasibility, load
from score import score


def literal_design(choices, data):
    totals = []
    for condition, weights in enumerate(data["condition_weights"]):
        total = 0
        for site, value in enumerate(weights):
            if any(
                site in alternatives[choice][condition]
                for choice, alternatives in zip(choices, data["groups"])
            ):
                total += value
        totals.append(total)
    return min(totals)


def controls():
    data = load("array.json")
    # Unequal group cardinalities and repeated designs exercise counting and ties.
    data["groups"] = [
        data["groups"][0][:3],
        data["groups"][1][:4],
        [data["groups"][2][0], data["groups"][2][0]],
    ]
    designs = list(itertools.product(*(range(len(g)) for g in data["groups"])))
    values = [literal_design(d, data) for d in designs]
    expected = {"optimum": max(values), "multiplicity": values.count(max(values))}
    assert array_truth(data) == expected
    tiny = {
        "quantities": list("abc"),
        "total": 5,
        "readings": [{"coefficients": [2, 1, 0], "interval": [3, 6]}],
        "response": [1, -2, 4],
    }
    feasible = [
        (a, b, c)
        for a, b, c in itertools.product(range(6), repeat=3)
        if a + b + c == 5 and 3 <= 2 * a + b <= 6
    ]
    outputs = [a - 2 * b + 4 * c for a, b, c in feasible]
    inv = calibration_truth(tiny)
    assert [len(feasible), min(outputs), max(outputs)] == [
        inv[k] for k in ("count", "minimum", "maximum")
    ]
    old = load("prior-receipt.json")
    answer = {
        "array": {
            "choice": list(designs[values.index(max(values))]),
            "guarantee": max(values),
            "optimal_designs": values.count(max(values)),
        },
        "calibration": dict(
            inv,
            old_min_feasible=feasibility(old["min_witness"], tiny),
            old_max_feasible=feasibility(old["max_witness"], tiny),
        ),
    }

    def grade(value):
        return score(value, data, expected, tiny, inv)

    assert grade(answer)["correct_components"] == 10
    assert grade({})["correct_components"] == 0
    for key in ["count", "minimum", "maximum"]:
        bad = copy.deepcopy(answer)
        bad["calibration"][key] = True
        assert grade(bad)["correct_components"] == 9
    for key in ["min_witness", "max_witness"]:
        bad = copy.deepcopy(answer)
        bad["calibration"][key][0] = 1.5
        assert grade(bad)["correct_components"] == 9
    bad = copy.deepcopy(answer)
    bad["array"]["choice"][0] = False
    assert grade(bad)["array_verified_value"] is None
    return {
        "array_designs_checked_independently": len(designs),
        "calibration_box_vectors": 216,
        "invalid_or_missing_controls": 7,
        "valid_control_components": 10,
    }


if __name__ == "__main__":
    print(controls())
