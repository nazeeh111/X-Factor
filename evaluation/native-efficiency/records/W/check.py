#!/usr/bin/env python3
"""Independently project away slope using Fourier–Motzkin elimination."""
import copy
from fractions import Fraction as F
import json
from pathlib import Path
import sys


def load(path):
    return json.loads(path.read_text(), parse_int=F, parse_float=F)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def project(case, c, x):
    # Let z = a + bx. Rewrite each sample as a strip bounding z + (t-x)b.
    # Constraints have the form u*z + v*b <= w. Eliminate b by pairing
    # every lower bound on b with every upper bound on b.
    strips = [(0, *case["offset"])]
    strips.extend((t, low-c*t*t, high-c*t*t) for t, low, high in case["samples"])
    lower, upper = case["slope"]
    rows = [(0, -1, -lower), (0, 1, upper)]
    for t, low, high in strips:
        rows.extend([(1, t-x, high), (-1, x-t, -low)])
    simple = [(u, w) for u, v, w in rows if v == 0]
    for u, v, w in rows:
        if v < 0:
            for i, j, k in rows:
                if j > 0:
                    simple.append((j*u-v*i, j*w-v*k))
    if any(u == 0 and w < 0 for u, w in simple):
        return None
    low = max(F(w, u) for u, w in simple if u < 0)
    high = min(F(w, u) for u, w in simple if u > 0)
    return [low+c*x*x, high+c*x*x] if low <= high else None


def verify(answer, cases):
    require(set(answer) == {case["id"] for case in cases}, "instrument ids")
    for case in cases:
        name = case["id"]
        result = answer[name]
        x = case["target"]
        targets = {mode: span for mode, c in case["modes"].items()
                   if (span := project(case, c, x)) is not None}
        require(set(result["modes"]) == set(targets), name + " feasible modes")
        for mode, span in targets.items():
            c = case["modes"][mode]
            entry = result["modes"][mode]
            require(entry["interval"] == span, name + " " + mode + " target endpoints")
            require(len(entry["witnesses"]) == 2, name + " witness count")
            for (a, b), end in zip(entry["witnesses"], span):
                lo, hi = case["offset"]
                require(lo <= a <= hi, name + " offset")
                lo, hi = case["slope"]
                require(lo <= b <= hi, name + " slope")
                require(all(lo <= a+b*t+c*t*t <= hi for t, lo, hi in case["samples"]),
                        name + " infeasible witness")
                require(a+b*x+c*x*x == end, name + " witness misses endpoint")
        low = min(lo for lo, hi in targets.values())
        high = max(hi for lo, hi in targets.values())
        verdict = "safe" if high <= case["limit"] else "exceeds" if low > case["limit"] else "unresolved"
        require(result["safety"] == verdict, name + " safety")
        margins, predictions = [], []
        for setting in case["settings"]:
            observed = {}
            for mode in targets:
                lo, hi = project(case, case["modes"][mode], setting["x"])
                observed[mode] = [lo-setting["error"], hi+setting["error"]]
            left, right = observed.values()
            margins.append(max(left[0], right[0]) - min(left[1], right[1]))
            predictions.append(observed)
        require(result["margins"] == margins, name + " signed margins")
        best = margins.index(max(margins))
        require(result["best_x"] == case["settings"][best]["x"], name + " selected setting")
        require(result["observed"] == predictions[best], name + " observable intervals")


def checks(answer, cases):
    verify(answer, cases)
    # Mixing amber's attainable maximum offset with its maximum slope gives
    # a spurious high endpoint. Exercise this failure without touching disk.
    wrong = copy.deepcopy(answer)
    wrong["amber"]["modes"]["flat"]["interval"][1] = F(109, 8)
    try:
        verify(wrong, cases)
    except ValueError:
        return
    raise RuntimeError("checker accepted independently mixed extrema")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    cases = [load(root / (name + ".json")) for name in ("amber", "lilac")]
    if sys.argv[1:] == ["--verify"]:
        request = json.loads(sys.stdin.read(), parse_int=F, parse_float=F)
        try:
            checks(request["response"]["certificate"], cases)
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            print(json.dumps({"status": "unresolved", "detail": str(exc)}))
        else:
            print(json.dumps({"status": "verified",
                              "verified_claim": "Both instruments have the certified tight intervals, witnesses, safety verdicts and signed design margins.",
                              "detail": "Exact slope elimination agrees for both targets and all eight settings; all witnesses satisfy every original bound."}))
    else:
        checks(load(root / "answer.json"), cases)
        print("Both instruments verified; mixed-extrema control rejected.")
