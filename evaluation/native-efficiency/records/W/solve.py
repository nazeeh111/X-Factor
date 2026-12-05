"""Calibrate the two instruments using exact rational polygon vertices."""
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path


def vertices(case, curvature):
    # Every triple is one closed half-plane p*a + q*b <= r.
    planes = []
    def bound(p, q, low, high):
        planes.extend([(-p, -q, -low), (p, q, high)])
    bound(1, 0, *case["offset"])
    bound(0, 1, *case["slope"])
    for x, low, high in case["samples"]:
        bias = curvature*x*x
        bound(1, x, low-bias, high-bias)

    result = set()
    for (p, q, r), (s, t, u) in combinations(planes, 2):
        det = p*t-q*s
        if det:
            a, b = F(r*t-q*u, det), F(p*u-r*s, det)
            if all(i*a+j*b <= k for i, j, k in planes):
                result.add((a, b))
    return result


def extremes(points, c, x):
    vals = sorted((a+b*x+c*x*x, (a, b)) for a, b in points)
    return vals[0], vals[-1]


def solve(case):
    modes, feasible = {}, {}
    for name, c in case["modes"].items():
        points = vertices(case, c)
        if points:
            feasible[name] = (points, c)
            ends = extremes(points, c, case["target"])
            modes[name] = {"interval": [v for v, _ in ends],
                           "witnesses": [point for _, point in ends]}
    if len(feasible) != 2:
        raise ValueError("This two-mode design requires two feasible modes.")
    lo = min(m["interval"][0] for m in modes.values())
    hi = max(m["interval"][1] for m in modes.values())
    safety = "safe" if hi <= case["limit"] else "exceeds" if lo > case["limit"] else "unresolved"
    margins, predictions = [], []
    for setting in case["settings"]:
        x, err = setting["x"], setting["error"]
        observed = {}
        for name, (points, c) in feasible.items():
            (low, _), (high, _) = extremes(points, c, x)
            observed[name] = [low-err, high+err]
        predictions.append(observed)
        margins.append(max(v[0] for v in observed.values()) -
                       min(v[1] for v in observed.values()))
    best = margins.index(max(margins))
    return {"modes": modes, "safety": safety, "margins": margins,
            "best_x": case["settings"][best]["x"], "observed": predictions[best]}


def read(name):
    return json.loads(Path(name).read_text(), parse_float=F, parse_int=F)


if __name__ == "__main__":
    answers = {}
    for name in ("amber.json", "lilac.json"):
        case = read(name)
        answers[case["id"]] = solve(case)
    Path("answer.json").write_text(json.dumps(answers, indent=2, default=float) + "\n")
