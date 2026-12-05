"""Independently project each feasible calibration strip onto a reading."""
import copy
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(), parse_float=Q)


def demand(condition, detail):
    if not condition:
        raise ValueError(detail)


def projection(case, c, z):
    # Let t be the reading at z. Then a = t - z*b - c*z².
    # Each row takes the form A*t + B*b <= D. Eliminate b.
    rows = [(0, 1, case["slope"][1]), (0, -1, -case["slope"][0])]
    for x, low, high in [(0, *case["offset"]), *case["samples"]]:
        shift = c * (x*x - z*z)
        rows.extend([(1, x-z, high-shift), (-1, z-x, shift-low)])
    constraints = [(a, d) for a, b, d in rows if b == 0]
    for a, b, d in rows:
        if b <= 0:
            continue
        for u, v, w in rows:
            if v < 0:
                constraints.append((b*u - v*a, b*w - v*d))
    if any(a == 0 and d < 0 for a, d in constraints):
        return None
    lo = max(Q(d, a) for a, d in constraints if a < 0)
    hi = min(Q(d, a) for a, d in constraints if a > 0)
    return (lo, hi) if lo <= hi else None


def verify_case(case, result):
    z = case["target"]
    modes = {}
    for name, c in case["modes"].items():
        endpoints = projection(case, c, z)
        if endpoints is None:
            continue
        modes[name] = endpoints
        mode = result["modes"][name]
        demand(mode["interval"] == list(endpoints), f"{name} target interval")
        demand(len(mode["witnesses"]) == 2, f"{name} witness count")
        for witness, endpoint in zip(mode["witnesses"], endpoints):
            a, b = witness
            demand(case["offset"][0] <= a <= case["offset"][1], f"{name} offset")
            demand(case["slope"][0] <= b <= case["slope"][1], f"{name} slope")
            for x, lo, hi in case["samples"]:
                demand(lo <= a+b*x+c*x*x <= hi, f"{name} row at {x}")
            demand(a+b*z+c*z*z == endpoint, f"{name} unattained endpoint")
    demand(set(result["modes"]) == set(modes), "feasible modes")
    limit = case["limit"]
    safety = "unresolved"
    if all(high <= limit for low, high in modes.values()):
        safety = "safe"
    elif all(low > limit for low, high in modes.values()):
        safety = "exceeds"
    demand(result["safety"] == safety, "safety")
    candidates = []
    for setting in case["settings"]:
        x, e = setting["x"], setting["error"]
        intervals = {}
        for name in modes:
            lo, hi = projection(case, case["modes"][name], x)
            intervals[name] = [lo-e, hi+e]
        intersect_lo = max(pair[0] for pair in intervals.values())
        intersect_hi = min(pair[1] for pair in intervals.values())
        candidates.append((intersect_lo-intersect_hi, x, intervals))
    demand(result["margins"] == [row[0] for row in candidates], "signed margins")
    _, x, obs = max(candidates, key=lambda row: row[0])
    demand(result["best_x"] == x and result["observed"] == obs, "measurement plan")


def verify(answer):
    demand(set(answer) == {"amber", "lilac"}, "instrument identifiers")
    for instrument in ("amber", "lilac"):
        case = load(instrument + ".json")
        verify_case(case, answer[case["id"]])


if __name__ == "__main__":
    try:
        answer = load("answer.json")
        verify(answer)
        # The largest feasible flat offset and slope cannot occur together.
        wrong = copy.deepcopy(answer)
        wrong["amber"]["modes"]["flat"]["interval"][1] = Q(3) + Q(17, 8)*5
        try:
            verify(wrong)
        except ValueError:
            pass
        else:
            raise ValueError("control accepted incompatible marginal extrema")
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        sys.exit(str(exc))
    print("Both calibration cases passed. Incompatible-extrema control rejected.")
