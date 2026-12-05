"""Score a handoff using intersection of half planes and explicit witness checks."""
import itertools
import json
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
EPS = 1e-7


def constraints(d, c):
    lo, hi = d["offset"]
    bottom, top = d["slope"]
    planes = [(1, 0, hi), (-1, 0, -lo), (0, 1, top), (0, -1, -bottom)]
    for x, low, high in d["samples"]:
        planes.extend([(1, x, high-c*x*x), (-1, -x, c*x*x-low)])
    return planes


def feasible(a, b, planes):
    return all(p*a+q*b <= r+EPS for p, q, r in planes)


def vertices(planes):
    points = []
    for (p, q, r), (s, t, u) in itertools.combinations(planes, 2):
        det = p*t - q*s
        if det:
            a, b = (r*t-q*u)/det, (p*u-r*s)/det
            if feasible(a, b, planes):
                points.append((a, b))
    return points


def oracle(d):
    target = d["target"]
    models = {}
    settings = d["settings"]
    bands = [{} for _ in settings]
    for mode, c in d["modes"].items():
        v = vertices(constraints(d, c))
        if not v:
            continue
        def extrema(x):
            z = [a+b*x+c*x*x for a, b in v]
            return min(z), max(z)
        models[mode] = extrema(target)
        for item, band in zip(settings, bands):
            left, right = extrema(item["x"])
            err = item["error"]
            band[mode] = [left-err, right+err]
    margins = [max(l for l, h in band.values())-min(h for l, h in band.values()) for band in bands]
    winner = max(range(len(margins)), key=margins.__getitem__)
    limit = d["limit"]
    safety = "unresolved"
    if max(h for l, h in models.values()) <= limit:
        safety = "safe"
    elif min(l for l, h in models.values()) > limit:
        safety = "exceeds"
    return models, safety, margins, settings[winner]["x"], bands[winner]


def close(x, y):
    return len(x) == len(y) and all(math.isfinite(a) and abs(a-b)<EPS for a,b in zip(x,y))


def verify(folder):
    answer = json.loads((folder/"answer.json").read_text())
    for label in ["amber", "lilac"]:
        d = json.loads((BASE/"cases"/(label+".json")).read_text())
        out = answer[label]
        models, safety, margins, best, observed = oracle(d)
        assert set(out["modes"]) == set(models)
        for mode, target_band in models.items():
            c = d["modes"][mode]
            entry = out["modes"][mode]
            assert close(entry["interval"], target_band)
            assert len(entry["witnesses"]) == 2
            for (a,b), value in zip(entry["witnesses"], target_band):
                assert feasible(a,b,constraints(d,c))
                x = d["target"]
                assert abs(a+b*x+c*x*x-value)<EPS
        assert out["safety"] == safety and out["best_x"] == best
        assert close(out["margins"], margins)
        assert all(close(out["observed"][m], band) for m,band in observed.items())


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
    print("Both calibrations match independently computed extrema and observable bands.")
