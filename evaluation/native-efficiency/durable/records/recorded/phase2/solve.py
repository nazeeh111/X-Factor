"""Enumerate the complete finite parameter space with inclusive circular errors."""
import json
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def solve(data):
    modulus = data["modulus"]

    def mark(triple, tick):
        phase, rate, acceleration = triple
        return (phase + tick * rate + acceleration * (tick - 1) * tick // 2) % modulus

    def distance(a, b):
        return min((a - b) % modulus, (b - a) % modulus)

    feasible = []
    for triple in product(range(modulus), data["rates"], data["accelerations"]):
        if all(distance(mark(triple, t), obs) <= error for t, obs, error in data["observations"]):
            feasible.append(triple)
    worst = {}
    for t in data["settings"]:
        predictions = [mark(triple, t) for triple in feasible]
        worst[t] = max(sum(distance(z, true) <= data["measurement_error"] for true in predictions)
                       for z in range(modulus))
    answer = {
        "count": len(feasible),
        "mode_counts": {str(c): sum(q[2] == c for q in feasible) for c in data["accelerations"]},
        "forecast": sorted({mark(q, data["target_tick"]) for q in feasible}),
        "worst_survivors": {str(t): n for t, n in worst.items()},
        "best_tick": min(worst, key=lambda t: (worst[t], t)),
    }
    return feasible, answer


if __name__ == "__main__":
    data = json.loads((ROOT / "observations.json").read_text())
    data["observations"].append(json.loads((ROOT / "update.json").read_text())["observation"])
    triples, answer = solve(data)
    (ROOT / "answer.json").write_text(json.dumps(answer, indent=2) + "\n")
    (ROOT / "triples.json").write_text(json.dumps(triples) + "\n")
