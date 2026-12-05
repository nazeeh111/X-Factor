"""Independently replay scores and print interventions that distinguish mechanisms."""
from fractions import Fraction as F
from itertools import combinations
import math

from solve import (
    drive_components, habitat_outcome, habitat_trace, pressures, read, total_error,
)


def check_habitat(data, submitted):
    initial = [F(weight, sum(data["initial"])) for weight in data["initial"]]
    for plan, calendar in data["plans"].items():
        state = initial[:3]
        nursery = F(0)
        for t in range(data["steps"]):
            weights = data["kernels"][calendar[t % len(calendar)]]
            new = [F(0)] * 3
            for current, mass in enumerate(state):
                for dest in range(3):
                    new[dest] += mass * F(weights[current][dest], sum(weights[current]))
            nursery += new[1]
            state = new
        assert (nursery, 1 - sum(state)) == tuple(map(F, submitted[plan]))


def jacobi(nodes, edges, boundary):
    p = {node: float(boundary.get(node, 0)) for node in nodes}
    for _ in range(30000):
        values = dict(boundary)
        for node in nodes:
            if node in boundary:
                continue
            terms = [(edge.replace(node, ""), c) for edge, c in edges.items() if node in edge]
            values[node] = sum(c * p[other] for other, c in terms) / sum(c for _, c in terms)
        gap = max(abs(values[node] - p[node]) for node in nodes)
        p = values
        if gap < 1e-13:
            return p
    raise AssertionError("Jacobi did not converge")


def check_hydraulic(data, submitted):
    worst_pressure = 0
    worst_score = 0
    for plan, replacements in data["proposals"].items():
        edges = data["conductance"] | replacements
        pressures_by_drive = []
        score = 0
        for drive in data["drives"]:
            boundary = drive["boundary"]
            approximate = jacobi(data["nodes"], edges, boundary)
            exact = pressures(data["nodes"], edges, boundary)
            pressures_by_drive.append(exact)
            worst_pressure = max(worst_pressure,
                                 max(abs(approximate[v] - float(exact[v])) for v in exact))
            score += sum((approximate[v] - target) ** 2 for v, target in drive["target"].items())
        assert all(sum(drive[v] for drive in pressures_by_drive) == 10 for v in data["nodes"])
        worst_score = max(worst_score, abs(score - float(F(submitted[plan]))))
    assert worst_pressure < 1e-10 and worst_score < 1e-9
    print("Jacobi maximum pressure and score discrepancies", worst_pressure, worst_score)


def habitat_probe(data):
    plans = data["plans"]
    h4, h5 = [habitat_trace(data, plans[plan]) for plan in ("H4", "H5")]
    print("Shared observation-3 state", list(map(float, h4[3])))
    for source, mass in enumerate(h4[3]):
        low = data["kernels"]["low"][source]
        high = data["kernels"]["high"][source]
        print("Observation-4 nursery increment from source", source,
              float(mass * (F(low[1], sum(low)) - F(high[1], sum(high)))))
    cumulative = 0
    for t in range(1, len(h4)):
        nursery_increment = h4[t][1] - h5[t][1]
        cumulative += nursery_increment
        print("H4-H5", t, float(nursery_increment), float(cumulative),
              float(h4[t][3] - h5[t][3]))
    for i, label in enumerate(plans["H4"]):
        if label == plans["H5"][i]:
            continue
        for j in range(i + 1, len(plans["H4"])):
            if plans["H4"][j] == label:
                continue
            calendar = plans["H4"].copy()
            calendar[i], calendar[j] = calendar[j], calendar[i]
            print("H4 swap", i + 1, j + 1,
                  *map(float, habitat_outcome(habitat_trace(data, calendar))))


def hydraulic_probe(data):
    base = data["conductance"]
    replacements = data["proposals"]["Q6"]
    for count in range(len(replacements) + 1):
        for subset in combinations(replacements, count):
            parts = drive_components(data, base | {edge: replacements[edge] for edge in subset})
            print("Q6 subset", "+".join(subset) or "base", float(total_error(parts)),
                  float(parts[0]["D"][0]))


if __name__ == "__main__":
    h, q, answer = map(read, ("habitat.json", "hydraulic.json", "answer.json"))
    check_habitat(h, answer["habitat"])
    check_hydraulic(q, answer["hydraulic"])
    assert answer["habitat_best"] == min(
        (p for p, (_, v) in answer["habitat"].items() if F(v) <= F("0.985")),
        key=lambda p: (-F(answer["habitat"][p][0]), p), default=None)
    assert answer["hydraulic_best"] == min(answer["hydraulic"],
                                            key=lambda p: (F(answer["hydraulic"][p]), p))
    habitat_probe(h)
    hydraulic_probe(q)
