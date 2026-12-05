"""Compute plan outcomes in exact rational arithmetic."""
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path


def read(name):
    return json.loads(Path(name).read_text())


def normalize(weights):
    return [F(weight, sum(weights)) for weight in weights]


def habitat_trace(data, calendar):
    kernels = {
        label: [normalize(row) for row in weights]
        for label, weights in data["kernels"].items()
    }
    state = normalize(data["initial"])
    trace = [state]
    for step in range(data["steps"]):
        kernel = kernels[calendar[step % len(calendar)]]
        state = [sum(mass * probability for mass, probability in zip(state, column))
                 for column in zip(*kernel)]
        assert sum(state) == 1 and all(mass >= 0 for mass in state)
        assert state[3] >= trace[-1][3]
        trace.append(state)
    return trace


def habitat_outcome(trace):
    return sum(row[1] for row in trace[1:]), trace[-1][3]


def neighbors(conductance):
    adjacent = defaultdict(dict)
    for (first, second), value in conductance.items():
        adjacent[first][second] = F(value)
        adjacent[second][first] = F(value)
    return adjacent


def linear_solve(matrix):
    for i in range(len(matrix)):
        pivot = next(j for j in range(i, len(matrix)) if matrix[j][i])
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        divisor = matrix[i][i]
        matrix[i] = [value / divisor for value in matrix[i]]
        for j, row in enumerate(matrix):
            if j != i and row[i]:
                factor = row[i]
                matrix[j] = [value - factor * reference
                             for value, reference in zip(row, matrix[i])]
    return [row[-1] for row in matrix]


def pressures(nodes, edges, boundary):
    adjacent = neighbors(edges)
    free = [node for node in nodes if node not in boundary]
    matrix = [
        [(sum(adjacent[node].values()) if other == node else
          -adjacent[node].get(other, F(0))) for other in free]
        + [sum(adjacent[node].get(other, F(0)) * value
               for other, value in boundary.items())]
        for node in free
    ]
    pressure = dict(boundary) | dict(zip(free, linear_solve(matrix)))
    for node in free:
        assert sum(c * (pressure[node] - pressure[other])
                   for other, c in adjacent[node].items()) == 0
    return pressure


def drive_components(data, edges):
    return [{target: (pressure[target], (pressure[target] - desired) ** 2)
             for target, desired in drive["target"].items()}
            for drive in data["drives"]
            for pressure in [pressures(data["nodes"], edges, drive["boundary"])]]


def total_error(components):
    return sum(error for drive in components for _, error in drive.values())


def solve(habitat, hydraulic):
    outcomes = {plan: habitat_outcome(habitat_trace(habitat, calendar))
                for plan, calendar in habitat["plans"].items()}
    components = {plan: drive_components(hydraulic, hydraulic["conductance"] | replacements)
                  for plan, replacements in hydraulic["proposals"].items()}
    scores = {plan: total_error(parts) for plan, parts in components.items()}
    qualifying = [plan for plan, (_, loss) in outcomes.items() if loss <= F("0.985")]
    habitat_best = min(qualifying, key=lambda plan: (-outcomes[plan][0], plan),
                       default=None)
    hydraulic_best = min(scores, key=lambda plan: (scores[plan], plan), default=None)
    return {
        "habitat": outcomes,
        "hydraulic": scores,
        "habitat_best": habitat_best,
        "hydraulic_best": hydraulic_best,
    }, components


if __name__ == "__main__":
    answer, components = solve(read("habitat.json"), read("hydraulic.json"))
    Path("answer.json").write_text(json.dumps(answer, indent=2, default=str) + "\n")
    Path("hydraulic_components.json").write_text(
        json.dumps(components, indent=2, default=str) + "\n"
    )
    print("Habitat winner", answer["habitat_best"])
    for plan, outcome in sorted(answer["habitat"].items(), key=lambda item: -item[1][0]):
        print(plan, *map(float, outcome))
    print("Hydraulic winner", answer["hydraulic_best"])
    for plan, score in sorted(answer["hydraulic"].items(), key=lambda item: item[1]):
        print(plan, float(score),
              [{target: tuple(map(float, values)) for target, values in drive.items()}
               for drive in components[plan]])
