"""Enumerate parameter triples and choose a minimax observation tick."""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def solve(data):
    modulus = data["modulus"]

    def predict(triple, tick):
        phase, rate, accel = triple
        return (phase + rate * tick + accel * tick * (tick - 1) // 2) % modulus

    def within(x, y, error):
        gap = abs(x - y) % modulus
        return min(gap, modulus - gap) <= error

    domain = itertools.product(range(modulus), data["rates"], data["accelerations"])
    feasible = sorted(triple for triple in domain if all(
        within(predict(triple, tick), mark, error)
        for tick, mark, error in data["observations"]
    ))
    modes = {str(c): sum(triple[2] == c for triple in feasible)
             for c in data["accelerations"]}
    forecast = sorted({predict(triple, data["target_tick"]) for triple in feasible})
    worst = {}
    for tick in data["settings"]:
        predictions = [predict(triple, tick) for triple in feasible]
        worst[str(tick)] = max(
            sum(within(mark, obs, data["measurement_error"]) for mark in predictions)
            for obs in range(modulus)
        )
    best = min(data["settings"], key=lambda tick: (worst[str(tick)], tick))
    return dict(count=len(feasible), mode_counts=modes, forecast=forecast,
                worst_survivors=worst, best_tick=best), feasible


def main():
    data = json.loads((HERE / "observations.json").read_text())
    update = json.loads((HERE / "update.json").read_text())
    data["observations"].append(update["observation"])
    answer, feasible = solve(data)
    for name, value in (("answer.json", answer), ("feasible_triples.json", feasible)):
        (HERE / name).write_text(json.dumps(value, indent=2) + "\n")


if __name__ == "__main__":
    main()
