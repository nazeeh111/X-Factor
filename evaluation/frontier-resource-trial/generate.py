"""Build two independently seeded grids and deterministic greedy incumbents."""
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
SEEDS = {"A": 1973269081, "B": 3035003929}


def build(seed):
    rng = Random(seed)
    fixture = {
        "side": 96, "count": 46,
        "obstacles": [[rng.randrange(10, 86), rng.randrange(10, 86), rng.randrange(5, 14)]
                      for _ in range(8)],
    }
    allowed = [
        (x, y) for x in range(fixture["side"]) for y in range(fixture["side"])
        if all((x-a)**2 + (y-b)**2 > r*r for a, b, r in fixture["obstacles"])
    ]
    best = (0, [])
    for _ in range(8):
        selected = []
        point = rng.choice(allowed)
        nearest = [2*fixture["side"]**2] * len(allowed)
        separation = nearest[0]
        while len(selected) < fixture["count"]:
            selected.append(point)
            x, y = point
            nearest = [min(old, (x-a)**2 + (y-b)**2) for old, (a, b) in zip(nearest, allowed)]
            index = max(range(len(nearest)), key=nearest.__getitem__)
            point = allowed[index]
            if len(selected) < fixture["count"]:
                separation = nearest[index]
        best = max(best, (separation, selected))
    return fixture, {"score": best[0], "points": best[1]}


if __name__ == "__main__":
    for label, seed in SEEDS.items():
        fixture, incumbent = build(seed)
        dest = HERE / "instances" / label
        dest.mkdir(exist_ok=True)
        for name, data in (("instance.json", fixture), ("incumbent.json", incumbent)):
            (dest / name).write_text(json.dumps(data, separators=(",", ":")) + "\n")
