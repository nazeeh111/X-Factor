"""Independent exact check by eliminating the offset and sweeping feasible slopes."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(), parse_float=F, parse_int=F)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def projected(case, c, x):
    # At a given b, every row gives lower and upper affine bounds on a.
    rows = [(0, *case["offset"]), *case["samples"]]
    lower = [(-s, l-c*s*s) for s, l, h in rows]
    upper = [(-s, h-c*s*s) for s, l, h in rows]
    left, right = case["slope"]
    for m, p in lower:
        for n, q in upper:
            # Feasibility requires m*b+p <= n*b+q for every lower/upper pair.
            if m > n:
                right = min(right, (q-p)/(m-n))
            elif m < n:
                left = max(left, (q-p)/(m-n))
            elif p > q:
                return None
    if left > right:
        return None

    def extremum(lines, envelope, outer):
        # The envelope is affine between crossings. Adding b*x preserves that.
        slopes = [left, right]
        for i, (m, p) in enumerate(lines):
            for n, q in lines[:i]:
                if m != n:
                    cross = (q-p)/(m-n)
                    if left <= cross <= right:
                        slopes.append(cross)
        return outer(c*x*x + b*x + envelope(m*b+p for m,p in lines) for b in slopes)

    return [extremum(lower, max, min), extremum(upper, min, max)]


def verify(case, saved):
    tag = case["id"]
    t = case["target"]
    intervals = {}
    for mode, c in case["modes"].items():
        interval = projected(case, c, t)
        if interval is None:
            continue
        intervals[mode] = interval
        actual = saved["modes"][mode]
        require(actual["interval"] == interval, f"{tag} {mode} target endpoint")
        require(len(actual["witnesses"]) == 2, f"{tag} witness count")
        for endpoint, (a,b) in zip(interval, actual["witnesses"]):
            require(case["slope"][0] <= b <= case["slope"][1], f"{tag} slope")
            for s, low, high in [(0,*case["offset"]), *case["samples"]]:
                require(low <= a+b*s+c*s*s <= high, f"{tag} {mode} witness feasibility")
            require(a+b*t+c*t*t == endpoint, f"{tag} {mode} witness attainment")
    require(intervals.keys() == saved["modes"].keys(), f"{tag} feasible modes")
    limits = [end for pair in intervals.values() for end in pair]
    verdict = ("safe" if max(limits) <= case["limit"] else
               "exceeds" if min(limits) > case["limit"] else "unresolved")
    require(saved["safety"] == verdict, f"{tag} safety")

    margins, predictions = [], []
    for setting in case["settings"]:
        obs = {}
        for mode in intervals:
            low, high = projected(case, case["modes"][mode], setting["x"])
            obs[mode] = [low-setting["error"], high+setting["error"]]
        margins.append(max(v[0] for v in obs.values()) - min(v[1] for v in obs.values()))
        predictions.append(obs)
    require(saved["margins"] == margins, f"{tag} signed margins")
    best = margins.index(max(margins))
    require(saved["best_x"] == case["settings"][best]["x"], f"{tag} best setting")
    require(saved["observed"] == predictions[best], f"{tag} observable intervals")


if __name__ == "__main__":
    answer = read("answer.json")
    require(set(answer) == {"amber", "lilac"}, "instrument ids")
    for instrument in ("amber", "lilac"):
        case = read(instrument + ".json")
        verify(case, answer[instrument])

    # Combine amber's largest offset and largest flat-mode slope. Both are
    # individually possible, but the pair violates the calibration at x=2.
    wrong = deepcopy(answer["amber"])
    wrong["modes"]["flat"]["interval"][1] = F(3) + 5*F("2.125")
    try:
        verify(read("amber.json"), wrong)
    except ValueError as error:
        require(str(error) == "amber flat target endpoint", "unexpected rejection")
    else:
        raise RuntimeError("independent-extremes mutation was accepted")
    print("Both answers verified; independent-extremes mutation rejected.")
