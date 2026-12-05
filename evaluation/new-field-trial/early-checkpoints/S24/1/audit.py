from fractions import Fraction as F
from itertools import cycle, islice
import json
from pathlib import Path

threshold = F("0.985")

def load(filename):
    return json.loads(Path(filename).read_text(), parse_float=F)

def habitat_results(data):
    kernels = {label: [[F(weight) / sum(row) for weight in row] for row in matrix]
               for label, matrix in data["kernels"].items()}
    initial = [F(w) / sum(data["initial"]) for w in data["initial"]]
    results = {}
    histories = {}
    for plan, calendar in data["plans"].items():
        labels = list(islice(cycle(calendar), data["steps"]))
        history = [initial]
        for label in labels:
            previous = history[-1]
            next_mass = [sum(previous[i] * kernels[label][i][j] for i in range(4))
                         for j in range(4)]
            assert sum(next_mass) == 1 and next_mass[3] >= previous[3]
            history.append(next_mass)
        total = sum(mass[1] for mass in history[1:])
        loss = history[-1][3]

        reward = [F(0)] * 4
        terminal = [F(0), F(0), F(0), F(1)]
        for label in reversed(labels):
            kernel = kernels[label]
            reward = [sum(p * (r + (j == 1)) for j, (p, r) in enumerate(zip(row, reward)))
                      for row in kernel]
            terminal = [sum(p * v for p, v in zip(row, terminal)) for row in kernel]
        assert sum(p * r for p, r in zip(initial, reward)) == total
        assert sum(p * v for p, v in zip(initial, terminal)) == loss
        results[plan] = (total, loss)
        histories[plan] = history
    best = min((p for p, (_, loss) in results.items() if loss <= threshold),
               key=lambda p: (-results[p][0], p), default=None)
    return results, best, histories

def write_answer(answer):
    temporary = Path("answer.tmp")
    temporary.write_text(json.dumps(answer, indent=2) + "\n")
    temporary.replace("answer.json")

def solve_linear(augmented):
    size = len(augmented)
    for j in range(size):
        pivot = next(i for i in range(j, size) if augmented[i][j])
        augmented[pivot], augmented[j] = augmented[j], augmented[pivot]
        row = augmented[j]
        row[:] = [value / row[j] for value in row]
        for i in range(size):
            if i != j:
                multiplier = augmented[i][j]
                augmented[i] = [a - multiplier * b for a, b in zip(augmented[i], row)]
    return [row[-1] for row in augmented]

def pressure(nodes, conductance, boundary):
    adjacency = {u: {} for u in nodes}
    for (u, v), c in conductance.items():
        adjacency[u][v] = adjacency[v][u] = F(c)
    free = [u for u in nodes if u not in boundary]
    matrix = []
    for u in free:
        links = adjacency[u]
        row = [sum(links.values()) if u == v else F(-links.get(v, 0)) for v in free]
        rhs = sum(links.get(v, F(0)) * F(p) for v, p in boundary.items())
        matrix.append(row + [rhs])
    result = dict(boundary)
    result.update(zip(free, solve_linear(matrix)))
    flux = {u: sum(c * (result[u] - result[v]) for v, c in adjacency[u].items())
            for u in nodes}
    assert all(flux[u] == 0 for u in free)
    assert sum(flux.values()) == 0
    return result

def hydraulic_results(data):
    scores = {}
    pressures = {}
    for proposal, replacements in data["proposals"].items():
        conductance = data["conductance"] | replacements
        drive_pressures = [pressure(data["nodes"], conductance, d["boundary"])
                           for d in data["drives"]]
        drives = data["drives"]
        if len(drives) == 2 and drives[0]["boundary"].keys() == drives[1]["boundary"].keys():
            boundary_sum = {drives[0]["boundary"][u] + drives[1]["boundary"][u]
                            for u in drives[0]["boundary"]}
            if len(boundary_sum) == 1:
                common_sum = boundary_sum.pop()
                assert all(drive_pressures[0][u] + drive_pressures[1][u] == common_sum
                           for u in data["nodes"])
        scores[proposal] = sum((sol[u] - target)**2
                               for sol, d in zip(drive_pressures, drives)
                               for u, target in d["target"].items())
        pressures[proposal] = drive_pressures
    best = min(scores, key=lambda q: (scores[q], q), default=None)
    return scores, best, pressures

def diagnostics(habitat, hydraulic, histories, solutions):
    h4, h5 = histories["H4"], histories["H5"]
    print("Habitat H4 minus H5 nursery by observation:",
          [round(float(x[1] - y[1]), 9) for x, y in zip(h4[1:], h5[1:])])
    print("Habitat H4 minus H5 loss by observation:",
          [round(float(x[3] - y[3]), 9) for x, y in zip(h4[1:], h5[1:])])
    print("Habitat nursery and loss with each comparison calendar phase shifted once:")
    shifted = {p: c[1:] + c[:1] for p, c in habitat["plans"].items() if p in ("H4", "H5")}
    for p, values in habitat_results(habitat | {"plans": shifted})[0].items():
        print(p, [float(v) for v in values])
    for q, drives in solutions.items():
        print(q, [{u: float(solution[u]) for u in d["target"]}
                  for solution, d in zip(drives, hydraulic["drives"])])
    patches = hydraulic["proposals"]["Q4"]
    from itertools import combinations
    subsets = {"base": {}}
    for count in range(1, len(patches) + 1):
        subsets.update({"+".join(edges): {e: patches[e] for e in edges}
                        for edges in combinations(patches, count)})
    values, _, branch_solutions = hydraulic_results(hydraulic | {"proposals": subsets})
    print("Hydraulic Q4 edge-subset counterfactuals")
    for name, score in values.items():
        first, second = branch_solutions[name]
        print(name, float(score), [float(p) for p in (first["D"], first["G"], second["E"], second["G"])])

def main():
    habitat = load("habitat.json")
    hydraulic = load("hydraulic.json")
    occupancy, habitat_best, histories = habitat_results(habitat)
    scores, hydraulic_best, solutions = hydraulic_results(hydraulic)
    answer = {"habitat": {p: [float(reward), float(loss)] for p, (reward, loss) in occupancy.items()},
              "hydraulic": {q: float(score) for q, score in scores.items()},
              "habitat_best": habitat_best,
              "hydraulic_best": hydraulic_best}
    write_answer(answer)
    diagnostics(habitat, hydraulic, histories, solutions)

if __name__ == "__main__":
    main()
