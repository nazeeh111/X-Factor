"""Compute tight polynomial calibration bounds from closed linear constraints."""
import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def vertices(case, curvature):
    """Intersect pairs of boundary lines; retain points in every half-plane."""
    halfplanes = []
    def between(p, q, interval, adjustment=0):
        low, high = interval
        halfplanes.extend(((p, q, high - adjustment), (-p, -q, adjustment - low)))

    between(1, 0, case["offset"])
    between(0, 1, case["slope"])
    for x, low, high in case["samples"]:
        between(1, x, (low, high), curvature * x**2)

    points = set()
    for (p, q, h), (r, s, k) in combinations(halfplanes, 2):
        det = p * s - q * r
        if det:
            a = (s * h - q * k) / det
            b = (p * k - r * h) / det
            if all(u * a + v * b <= w for u, v, w in halfplanes):
                points.add((a, b))
    return sorted(points)


def solve(case):
    models = {}
    outputs = {}
    def extremes(points, c, x):
        pairs = [(a + b*x + c*x*x, (a, b)) for a, b in points]
        return min(pairs), max(pairs)

    for mode, c in case["modes"].items():
        points = vertices(case, c)
        if points:
            models[mode] = (points, c)
            low, high = extremes(points, c, case["target"])
            outputs[mode] = {"interval": [low[0], high[0]], "witnesses": [low[1], high[1]]}

    margins = []
    settings = []
    for setting in case["settings"]:
        x, error = setting["x"], setting["error"]
        observed = {}
        for mode, (points, c) in models.items():
            low, high = extremes(points, c, x)
            observed[mode] = [low[0] - error, high[0] + error]
        assert len(observed) == 2, "The two-mode comparison requires two feasible models"
        margins.append(max(i[0] for i in observed.values()) - min(i[1] for i in observed.values()))
        settings.append((x, observed))

    x, observed = settings[margins.index(max(margins))]
    intervals = [record["interval"] for record in outputs.values()]
    limit = case["limit"]
    safety = "unresolved"
    if all(hi <= limit for lo, hi in intervals):
        safety = "safe"
    elif all(lo > limit for lo, hi in intervals):
        safety = "exceeds"
    return dict(modes=outputs, safety=safety, margins=margins, best_x=x, observed=observed)


def number(value):
    if isinstance(value, Fraction):
        return int(value) if value.denominator == 1 else float(value)
    raise TypeError(type(value).__name__)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    answer = {}
    for name in ("amber", "lilac"):
        case = json.loads((root / (name + ".json")).read_text(), parse_float=Fraction, parse_int=Fraction)
        answer[case["id"]] = solve(case)
    (root / "answer.json").write_text(json.dumps(answer, indent=2, default=number) + "\n")
