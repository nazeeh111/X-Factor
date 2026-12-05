"""Exact two-parameter vertex enumeration for the two calibration instruments."""
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def vertices(case, curvature):
    # Intersect the lines bounding closed half-planes u*a + v*b <= w.
    planes = []

    def strip(u, v, low, high):
        planes.extend([(-u, -v, -low), (u, v, high)])

    strip(1, 0, *case["offset"])
    strip(0, 1, *case["slope"])
    for x, low, high in case["samples"]:
        shift = curvature * x * x
        strip(1, x, low - shift, high - shift)

    points = set()
    for (u, v, w), (p, q, r) in combinations(planes, 2):
        det = u*q - v*p
        if det:
            a, b = F(w*q - v*r, det), F(u*r - w*p, det)
            if all(i*a + j*b <= k for i, j, k in planes):
                points.add((a, b))
    return sorted(points)


def endpoints(points, c, x):
    values = sorted((a + b*x + c*x*x, (a, b)) for a, b in points)
    return [values[0], values[-1]]


def solve(case):
    modes, feasible = {}, {}
    for mode, c in case["modes"].items():
        points = vertices(case, c)
        if points:
            feasible[mode] = (c, points)
            ends = endpoints(points, c, case["target"])
            modes[mode] = {"interval": [v for v, _ in ends],
                           "witnesses": [w for _, w in ends]}
    if len(feasible) != 2:
        raise ValueError("Signed two-mode separation requires two feasible modes")
    intervals = [m["interval"] for m in modes.values()]
    safety = "unresolved"
    if max(hi for lo, hi in intervals) <= case["limit"]:
        safety = "safe"
    elif min(lo for lo, hi in intervals) > case["limit"]:
        safety = "exceeds"

    trials = []
    for setting in case["settings"]:
        x, err = setting["x"], setting["error"]
        observed = {}
        for mode, (c, points) in feasible.items():
            (low, _), (high, _) = endpoints(points, c, x)
            observed[mode] = [low - err, high + err]
        margin = max(v[0] for v in observed.values()) - min(v[1] for v in observed.values())
        trials.append((margin, x, observed))
    _, best_x, best_observed = max(trials, key=lambda trial: trial[0])
    return {"modes": modes, "safety": safety, "margins": [t[0] for t in trials],
            "best_x": best_x, "observed": best_observed}


if __name__ == "__main__":
    results = {}
    for name in ("amber", "lilac"):
        case = json.loads((HERE / f"{name}.json").read_text(), parse_float=F)
        results[case["id"]] = solve(case)
    (HERE / "answer.json").write_text(json.dumps(results, default=float, indent=2) + "\n")
