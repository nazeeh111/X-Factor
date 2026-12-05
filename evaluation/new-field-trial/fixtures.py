"""Build fixed synthetic inputs. Output is bit-reproducible on Python 3.10+."""

import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent


def habitat():
    rng = Random(47319)
    kernels = {}
    for name in ("low", "medium", "high"):
        matrix = [[rng.randrange(2, 19) for _ in range(4)] for _ in range(3)]
        matrix.append([0, 0, 0, 1])
        kernels[name] = matrix
    plans = {}
    for i in range(7):
        plans[f"H{i}"] = [rng.choice(tuple(kernels)) for _ in range(8)]
    return {"kernels": kernels, "plans": plans, "initial": [12, 5, 3, 0], "steps": 12}


def hydraulic():
    rng = Random(71511)
    nodes = list("ABCDEFGHIJ")
    edges = {}
    for i in range(10):
        for j in range(i + 1, 10):
            if j == i + 1 or rng.random() < .29:
                edges[nodes[i] + nodes[j]] = rng.randrange(2, 14)
    proposals = {"Q0": {}}
    pool = list(edges)
    for i in range(1, 8):
        proposals[f"Q{i}"] = {k: rng.randrange(2, 22) for k in rng.sample(pool, 3)}
    return {
        "nodes": nodes, "conductance": edges, "proposals": proposals,
        "drives": [
            {"boundary": {"A": 10, "J": 0}, "target": {"D": 6, "G": 4}},
            {"boundary": {"A": 0, "J": 10}, "target": {"E": 3, "G": 6}},
        ],
    }


def main():
    for name, data in (("habitat", habitat()), ("hydraulic", hydraulic())):
        (HERE / "common" / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
