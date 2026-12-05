"""Blind grading of answers, with witness validation and partial outcomes."""
import json
import sys
from pathlib import Path

from oracle import array_truth, calibration_truth, current, feasibility, load, response


def integer(x):
    return type(x) is int


def score(answer, network, best, data, truth):
    design = answer.get("array",{})
    choice = design.get("choice")
    witness_score = None
    if (isinstance(choice, list) and len(choice) == len(network["groups"]) and all(
        integer(index) and 0 <= index < len(group) for index,group in zip(choice,network["groups"]))):
        # Direct set unions here are independent of the bit masks in the optimality oracle.
        covered = [set() for _ in network["condition_weights"]]
        for options,index in zip(network["groups"], choice):
            for sites, additions in zip(covered, options[index]):
                sites.update(additions)
        witness_score = min(sum(weights[i] for i in sites)
                            for weights, sites in zip(network["condition_weights"], covered))
    claimed = design.get("guarantee")
    network_bits = [witness_score == best["optimum"], integer(claimed) and claimed == witness_score,
                     integer(design.get("optimal_designs")) and design["optimal_designs"] == best["multiplicity"]]
    diagnosis = answer.get("calibration",{})
    old = load("prior-receipt.json")
    inverse_bits = [integer(diagnosis.get(key)) and diagnosis[key] == truth[key]
                    for key in ("count","minimum","maximum")]
    for witness,endpoint in [("min_witness","minimum"),("max_witness","maximum")]:
        w = diagnosis.get(witness)
        inverse_bits.append(feasibility(w,data) and response(w,data) == truth[endpoint])
    for key,witness in [("old_min_feasible","min_witness"),("old_max_feasible","max_witness")]:
        inverse_bits.append(diagnosis.get(key) is feasibility(old[witness],data))
    return {"array_verified_value":witness_score, "array_components":network_bits,
        "calibration_components":inverse_bits,"array_complete":all(network_bits),
        "calibration_complete":all(inverse_bits), "correct_components":sum(network_bits + inverse_bits)}


def references():
    network = load("array.json")
    data = current()
    return network, array_truth(network), data, calibration_truth(data)


if __name__ == "__main__":
    refs = references()
    for path in map(Path,sys.argv[1:]):
        print(path,json.dumps(score(json.loads(path.read_text()), *refs)))
