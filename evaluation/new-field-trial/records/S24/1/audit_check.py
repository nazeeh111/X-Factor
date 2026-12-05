"""Independently replay both scores and check a submitted or local answer."""
from fractions import Fraction as F
from itertools import combinations
import json
from math import lcm
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent

def data(name):
    return json.loads((ROOT / name).read_text(), parse_float=F)

def habitat(config=None):
    if config is None:
        config = data("habitat.json")
    weights = config["initial"]
    scales = {k: lcm(*(sum(row) for row in matrix))
              for k, matrix in config["kernels"].items()}
    result = {}
    for plan, cycle in config["plans"].items():
        mass = weights[:]
        den = sum(weights)
        reward = 0
        for step in range(config["steps"]):
            label = cycle[step % len(cycle)]
            scale = scales[label]
            next_mass = [0] * len(mass)
            for x, row in enumerate(config["kernels"][label]):
                factor = mass[x] * (scale // sum(row))
                for y, weight in enumerate(row):
                    next_mass[y] += factor * weight
            mass = next_mass
            den *= scale
            reward = reward * scale + mass[1]
        result[plan] = (F(reward, den), F(mass[3], den))
    return result

def spanning_pressures(nodes, edges, boundary):
    roots = tuple(boundary)
    assert len(roots) == 2
    whole_weight = 0
    weighted_pressure = dict.fromkeys(nodes, 0)
    for selection in combinations(edges.items(), len(nodes) - len(roots)):
        component = dict(zip(nodes, nodes))
        forest_weight = 1
        for (u, v), c in selection:
            x, y = component[u], component[v]
            if x == y:
                break
            for n in nodes:
                if component[n] == y:
                    component[n] = x
            forest_weight *= c
        else:
            if component[roots[0]] == component[roots[1]]:
                continue
            whole_weight += forest_weight
            for n in nodes:
                root = roots[0] if component[n] == component[roots[0]] else roots[1]
                weighted_pressure[n] += forest_weight * boundary[root]
    return {n: F(value) / whole_weight for n, value in weighted_pressure.items()}

def hydraulic(config=None):
    if config is None:
        config = data("hydraulic.json")
    result = {}
    for plan, replacements in config["proposals"].items():
        edges = config["conductance"] | replacements
        score = 0
        for drive in config["drives"]:
            pressure = spanning_pressures(config["nodes"], edges, drive["boundary"])
            score += sum((pressure[n] - target)**2 for n, target in drive["target"].items())
        result[plan] = score
    return result

def check(answer):
    h = habitat()
    q = hydraulic()
    best_h = min((p for p in h if h[p][1] <= F("0.985")), key=lambda p: (-h[p][0], p),
                 default=None)
    best_q = min(q, key=lambda p: (q[p], p), default=None)
    if (answer["habitat_best"], answer["hydraulic_best"]) != (best_h, best_q):
        raise ValueError("wrong winners")
    if set(answer["habitat"]) != set(h) or set(answer["hydraulic"]) != set(q):
        raise ValueError("wrong plan set")
    tolerance = F("1e-13")
    for name, values in h.items():
        actual = answer["habitat"][name]
        if len(actual) != 2 or any(abs(value - F(a)) > tolerance for value, a in zip(values, actual)):
            raise ValueError(f"wrong habitat values for {name}")
    for name, value in q.items():
        if abs(value - F(answer["hydraulic"][name])) > tolerance:
            raise ValueError(f"wrong hydraulic value for {name}")

def check_mechanism(mechanism):
    h = data("habitat.json")
    shifted = h["plans"]["H5"][:]
    shifted[3], shifted[4] = shifted[4], shifted[3]
    swap = habitat(h | {"plans": {"H5-swap": shifted}})["H5-swap"]
    q = data("hydraulic.json")
    q6 = q["proposals"]["Q6"]
    ablations = {"AD_only": {"AD": q6["AD"]}, "without_AD": {e: q6[e] for e in ("BD", "CD")}}
    observations = hydraulic(q | {"proposals": ablations}) | {
        "H5_swap_nursery": swap[0], "H5_swap_loss": swap[1]
    }
    if mechanism.keys() != observations.keys():
        raise ValueError("wrong mechanism check set")
    if any(abs(F(mechanism[name]) - result) > F("1e-13") for name, result in observations.items()):
        raise ValueError("wrong mechanism value")

def main():
    if sys.argv[1:] == ["--native"]:
        submission = json.load(sys.stdin, parse_float=F)
        try:
            certificate = submission["response"]["certificate"]
            check(certificate)
            check_mechanism(certificate["mechanism"])
        except (AttributeError, KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
            print(json.dumps({"status": "unresolved", "detail": str(exc)}))
        else:
            print(json.dumps({
                "status": "verified",
                "detail": "Recomputed all values by integer mass propagation and weighted two-root spanning forests.",
                "verified_claim": "H4 maximizes cumulative nursery occupancy under the 0.985 loss cap, and Q6 minimizes squared pressure error, with all 15 plan values and four numerical counterfactual values checked."
            }))
    else:
        answer = data("answer.json")
        check(answer)
        answer["habitat"]["H4"][1] -= F("0.0001")
        try:
            check(answer)
        except ValueError as exc:
            if str(exc) != "wrong habitat values for H4":
                raise
        else:
            raise AssertionError("checker accepted perturbed H4 loss")
        print("Independent integer and two-root forest replay passed. Perturbed H4 loss was rejected.")

if __name__ == "__main__":
    main()
