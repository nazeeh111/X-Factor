"""Exact offline reference and scoring for accepted trial checkpoints."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATIONAL_TOLERANCE = Fraction(1, 10**9)


def load(path):
    return json.loads(path.read_text())


def habitat(revised):
    data = load(HERE / "common/habitat.json")
    matrices = {
        name: [[Fraction(x, sum(row)) for x in row] for row in rows]
        for name, rows in data["kernels"].items()
    }
    answers = {}
    for name, calendar in data["plans"].items():
        initial = data["initial"]
        distribution = [Fraction(x, sum(initial)) for x in initial]
        nursery = Fraction(0)
        for i in range(data["steps"]):
            matrix = matrices[calendar[(i - revised) % len(calendar)]]
            distribution = [sum(p * a for p, a in zip(distribution, column)) for column in zip(*matrix)]
            assert sum(distribution) == 1
            nursery += distribution[1]
        answers[name] = [nursery, distribution[-1]]
    feasible = [name for name, (_, loss) in answers.items() if loss <= Fraction(985, 1000)]
    return answers, min(feasible, key=lambda name: (-answers[name][0], name), default=None)


def solve(rows):
    for i, row in enumerate(rows):
        divisor = row[i]
        assert divisor
        rows[i] = [x / divisor for x in row]
        for j, other in enumerate(rows):
            if j != i:
                rows[j] = [x - other[i] * y for x, y in zip(other, rows[i])]
    return [row[-1] for row in rows]


def hydraulic(revised):
    data = load(HERE / "common/hydraulic.json")
    base = {edge: Fraction(g) for edge, g in data["conductance"].items()}
    if revised:
        base["AD"] /= 2
    errors = {}
    for name, proposal in data["proposals"].items():
        conductances = base | proposal
        energy = Fraction(0)
        for drive in data["drives"]:
            boundary = drive["boundary"]
            nodes = [v for v in data["nodes"] if v not in boundary]
            matrix = [[Fraction() for _ in range(len(nodes) + 1)] for _ in nodes]
            for edge, g in conductances.items():
                for u, v in (edge, edge[::-1]):
                    if u in boundary:
                        continue
                    row = matrix[nodes.index(u)]
                    row[nodes.index(u)] += g
                    if v in boundary:
                        row[-1] += g * boundary[v]
                    else:
                        row[nodes.index(v)] -= g
            pressure = dict(zip(nodes, solve(matrix))) | boundary
            for u in nodes:
                flow = 0
                for edge, g in conductances.items():
                    if u in edge:
                        v = edge.replace(u, "")
                        flow += g * (pressure[u] - pressure[v])
                assert flow == 0
            energy += sum((pressure[v] - target) ** 2 for v, target in drive["target"].items())
        errors[name] = energy
    ranking = sorted(errors, key=lambda name: (errors[name], name))
    return errors, ranking, [name for name, change in data["proposals"].items() if "AD" in change]


def expected(phase):
    abundance, best = habitat(phase == 2)
    pressure, ranking, fg = hydraulic(phase == 2)
    result = dict(habitat=abundance, habitat_best=best, hydraulic=pressure, hydraulic_best=ranking[0])
    if phase == 2:
        _, old_best = habitat(False)
        old_pressure, old_ranking, _ = hydraulic(False)
        result.update(
            habitat_winner_unchanged=best == old_best,
            hydraulic_ad_scores_unchanged=all(pressure[name] == old_pressure[name] for name in fg),
            hydraulic_ad_ranks_unchanged=all(ranking.index(name) == old_ranking.index(name) for name in fg),
        )
    return result


def equal(value, goal):
    if isinstance(goal, list):
        return isinstance(value, list) and len(value) == len(goal) and all(map(equal, value, goal))
    if isinstance(goal, Fraction):
        if isinstance(value, bool):
            return False
        try:
            return abs(Fraction(str(value)) - goal) <= RATIONAL_TOLERANCE
        except (ValueError, TypeError, ZeroDivisionError):
            return False
    return type(value) is type(goal) and value == goal


def grade(answer, phase):
    result = {}
    for key, truth in expected(phase).items():
        if isinstance(truth, dict):
            supplied = answer.get(key, {})
            if not isinstance(supplied, dict):
                result[key] = {"correct": [], "false": ["invalid map"], "missing": sorted(truth)}
                continue
            correct = [name for name, goal in truth.items() if name in supplied and equal(supplied[name], goal)]
            result[key] = {
                "correct": sorted(correct),
                "false": sorted(set(supplied) - set(correct)),
                "missing": sorted(set(truth) - set(supplied)),
            }
        else:
            result[key] = "missing" if key not in answer else "correct" if equal(answer[key], truth) else "false"
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("phase", type=int, choices=(1, 2))
    cli.add_argument("answer", type=Path, nargs="?")
    args = cli.parse_args()
    data = grade(load(args.answer), args.phase) if args.answer else expected(args.phase)
    print(json.dumps(data, default=str, indent=2))
