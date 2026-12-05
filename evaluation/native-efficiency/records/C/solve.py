"""Compute exact feasible vertices in the common offset/slope plane."""
import json
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def halfplanes(case, c):
    # Every triple denotes A*a + B*b <= bound.
    alo, ahi = case["offset"]
    blo, bhi = case["slope"]
    planes = [(-1, 0, -alo), (1, 0, ahi), (0, -1, -blo), (0, 1, bhi)]
    for x, low, high in case["samples"]:
        quadratic = c * x * x
        planes.extend([(-1, -x, quadratic - low), (1, x, high - quadratic)])
    return planes


def vertices(planes):
    found = set()
    for (a1, b1, k1), (a2, b2, k2) in combinations(planes, 2):
        det = a1 * b2 - b1 * a2
        if det:
            a = F(k1 * b2 - k2 * b1, det)
            b = F(a1 * k2 - a2 * k1, det)
            if all(u * a + v * b <= k for u, v, k in planes):
                found.add((a, b))
    return sorted(found)


def extrema(points, c, x):
    values = [(a + b*x + c*x*x, (a, b)) for a, b in points]
    return min(values), max(values)


def solve(case):
    shapes, modes = {}, {}
    for name, c in case["modes"].items():
        points = vertices(halfplanes(case, c))
        if not points:
            continue
        shapes[name] = points, c
        bounds = extrema(points, c, case["target"])
        modes[name] = {"interval": [v for v, _ in bounds],
                       "witnesses": [w for _, w in bounds]}
    limits = [m["interval"] for m in modes.values()]
    if max(v[1] for v in limits) <= case["limit"]:
        safety = "safe"
    elif min(v[0] for v in limits) > case["limit"]:
        safety = "exceeds"
    else:
        safety = "unresolved"
    margins, observed = [], []
    for setting in case["settings"]:
        x, error = setting["x"], setting["error"]
        intervals = {}
        for name, (points, c) in shapes.items():
            (lo, _), (hi, _) = extrema(points, c, x)
            intervals[name] = [lo-error, hi+error]
        margins.append(max(v[0] for v in intervals.values()) -
                       min(v[1] for v in intervals.values()))
        observed.append(intervals)
    best = margins.index(max(margins))
    return {"modes": modes, "safety": safety, "margins": margins,
            "best_x": case["settings"][best]["x"], "observed": observed[best]}


def number(q):
    return q.numerator if q.denominator == 1 else float(q)


if __name__ == "__main__":
    answer = {}
    for filename in ("amber.json", "lilac.json"):
        case = json.loads((ROOT / filename).read_text(), parse_float=F)
        answer[case["id"]] = solve(case)
    (ROOT / "answer.json").write_text(json.dumps(answer, default=number, indent=2) + "\n")
