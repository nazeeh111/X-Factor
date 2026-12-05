"""Check the saved answer by eliminating slope after substituting the reading."""
import json
from copy import deepcopy
from fractions import Fraction
from pathlib import Path


def projected(case, c, x):
    # Let t be the reading at x. At z the model reads t + (z-x)b + c(z²-x²).
    # Each row encodes A*t + B*b <= H.
    rows = [(0, 1, case["slope"][1]), (0, -1, -case["slope"][0])]
    for z, low, high in [(0, *case["offset"]), *case["samples"]]:
        shift = c * (z*z - x*x)
        rows.extend([(1, z-x, high-shift), (-1, x-z, shift-low)])
    projected_rows = [(a, h) for a, b, h in rows if b == 0]
    for a, b, h in rows:
        if b <= 0:
            continue
        for d, e, k in rows:
            if e < 0:
                projected_rows.append((b*d - e*a, b*k - e*h))
    if any(a == 0 and h < 0 for a, h in projected_rows):
        return None
    lo = max(h / a for a, h in projected_rows if a < 0)
    hi = min(h / a for a, h in projected_rows if a > 0)
    return [lo, hi] if lo <= hi else None


def require(test, label):
    if not test:
        raise ValueError(label)


def verify(case, saved):
    x = case["target"]
    active = {}
    for mode, c in case["modes"].items():
        interval = projected(case, c, x)
        if interval is None:
            continue
        active[mode] = interval
        rec = saved["modes"][mode]
        require(rec["interval"] == interval, f"{mode}: wrong target interval")
        require(len(rec["witnesses"]) == 2, f"{mode}: need two endpoint witnesses")
        for (a, b), endpoint in zip(rec["witnesses"], interval):
            require(case["offset"][0] <= a <= case["offset"][1], "offset bound")
            require(case["slope"][0] <= b <= case["slope"][1], "slope bound")
            for z, low, high in case["samples"]:
                require(low <= a + b*z + c*z*z <= high, f"{mode}: infeasible witness")
            require(a + b*x + c*x*x == endpoint, f"{mode}: wrong endpoint witness")
    require(set(active) == set(saved["modes"]), "feasible mode mismatch")

    lower = min(lo for lo, hi in active.values())
    upper = max(hi for lo, hi in active.values())
    limit = case["limit"]
    safety = "safe" if upper <= limit else "exceeds" if lower > limit else "unresolved"
    require(saved["safety"] == safety, "wrong safety")
    trials = []
    for setting in case["settings"]:
        obs = {}
        for mode in active:
            lo, hi = projected(case, case["modes"][mode], setting["x"])
            obs[mode] = [lo - setting["error"], hi + setting["error"]]
        first, second = obs.values()
        margin = max(first[0], second[0]) - min(first[1], second[1])
        trials.append((margin, setting["x"], obs))
    require(saved["margins"] == [trial[0] for trial in trials], "wrong signed margins")
    _, best, obs = max(trials, key=lambda trial: trial[0])
    require(saved["best_x"] == best and saved["observed"] == obs, "wrong best setting or intervals")


def load(path):
    return json.loads(path.read_text(), parse_int=Fraction, parse_float=Fraction)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    answer = load(root / "answer.json")
    cases = [load(root / (name + ".json")) for name in ("amber", "lilac")]
    require(set(answer) == {case["id"] for case in cases}, "instrument mismatch")
    for case in cases:
        verify(case, answer[case["id"]])

    # Plausible mistake: combine the largest feasible offset with the slope
    # of the upper endpoint even though these do not satisfy the rows together.
    bad = deepcopy(answer["amber"])
    rec = bad["modes"]["flat"]
    a, b = rec["witnesses"][0][0], rec["witnesses"][1][1]
    rec["interval"][1] = a + cases[0]["target"]*b
    rec["witnesses"][1] = [a, b]
    try:
        verify(cases[0], bad)
    except ValueError:
        pass
    else:
        raise RuntimeError("Checker accepted incompatible calibration extremes")
    print("Both saved answers verified. Incompatible-extremes control rejected.")
