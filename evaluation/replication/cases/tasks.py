"""Sealed, deterministic packet and scoring API. Python 3.10+, standard library."""
import json
import sys
from itertools import product
from math import gcd
from pathlib import Path

BASE = Path(__file__).resolve().parent
INPUTS = json.loads((BASE / "inputs.json").read_text(encoding="utf8"))
KEY = json.loads((BASE / "truth.json").read_text(encoding="utf8"))
WEIGHTS = {
    "R01": (6, 6, 8, 10, 12, 6, 12, 8, 8, 8, 16),
    "R02": (8, 16, 8, 6, 6, 18, 8, 8, 8, 14),
    "R03": (6, 8, 8, 10, 8, 10, 8, 16, 10, 16),
}
AUDITS = {
    "R01": (("peak", "local", "exponent", "probe"), "local"),
    "R02": (("control", "survive", "forecast", "span"), "span"),
    "R03": (("point", "count", "stock", "nominal"), "nominal"),
}
LABELS = ("keep", "confirm", "revise")
LIMIT = 10**9
MAX_BYTES = 32768


def ids() -> list[str]:
    return sorted(WEIGHTS)


def _validate(task, stage):
    if type(task) is not str or task not in WEIGHTS:
        raise ValueError("unrecognized task ID")
    if type(stage) is not int or stage not in (1, 2):
        raise ValueError("stage must be 1 or 2")


def packet(task: str, stage: int) -> str:
    _validate(task, stage)
    return (BASE / f"{task}.{stage}.txt").read_bytes().decode("utf8")


def _int(x):
    return type(x) is int and -LIMIT <= x <= LIMIT


def _vector(x, n):
    return type(x) is list and len(x) == n and all(map(_int, x))


def _safe_item(value, depth=0):
    # The transport is a flat record with up to two array levels. Reject
    # numeric overflows and floats the same way in the Python and CLI APIs.
    if type(value) is list:
        return depth < 2 and len(value) <= 256 and all(
            _safe_item(x, depth+1) for x in value)
    return value is None or type(value) in (str, bool) or _int(value)


def _matches(actual, expected):
    if type(expected) is int:
        return _int(actual) and actual == expected
    return (type(actual) is list and len(actual) == len(expected)
            and all(_matches(x, y) for x, y in zip(actual, expected)))


def _r01(data, stage, record, a):
    target = record["answer"]
    fixed = ("local", "probe", "volume", "exponent", "peak", "ties", "spectrum")
    checks = [_matches(a.get(key), target[key]) for key in fixed]
    pair = a.get("pair")
    if not _vector(pair, 2) or not (0 <= pair[0] < pair[1] < data["vertices"]):
        return checks + [False] * 4
    u, v = pair
    true_k = next(k for s, t, k in record["orders"] if (s, t) == (u, v))
    k, m = a.get("period"), a.get("modulus")
    n = data["vertices"]
    edges = data["A"] + data["B"] + data["C"] + [data["add"]] * (stage - 1)

    def apply_laplacian(z):
        out = [0] * n
        for s, t in edges:
            diff = z[s] - z[t]
            out[s] += diff
            out[t] -= diff
        return out[1:]

    correct = true_k > 1 and _matches(k, true_k)
    f, y = a.get("fire"), a.get("potential")
    upper = (_vector(f, n-1) and _int(k) and k > 0 and
             apply_laplacian([0] + f) == [k*((j == u) - (j == v)) for j in range(1, n)])
    lower = False
    if _vector(y, n-1) and _int(m) and m > 1:
        z = [0] + y
        lower = (gcd(z[u] - z[v], m) == 1 and
                 all(value % m == 0 for value in apply_laplacian(z)))
    strong = correct and upper and lower and m == k == target["peak"]
    return checks + [correct, upper, lower, strong]


def _r02(data, stage, record, a):
    target = record["answer"]
    nulls = list(data["nulls"])
    if stage == 2:
        nulls[-1] = data["replace"]

    def witness(pair, bound):
        if not _vector(pair, 2):
            return False
        e, b = pair
        n = data["target"]
        if not (data["epoch"][0] <= e <= data["epoch"][1]
                and data["second"][0] <= b <= data["second"][1]
                and n*data["period"][0] <= b-e <= n*data["period"][1]):
            return False
        if any(n*x < n*e + j*(b-e) < n*y
               for x, y in nulls for j in range(1, n)):
            return False
        return 2*(n*e + data["future_index"]*(b-e)) == n*bound

    p = a.get("period")
    checks = [_matches(a.get(key), target[key]) for key in ("span", "survive", "control")]
    checks += [_vector(p, 2) and p[i] == target["period"][i] for i in range(2)]
    checks += [_matches(a.get("forecast"), target["forecast"]),
               witness(a.get("first"), target["forecast"][0][0]),
               witness(a.get("last"), target["forecast"][-1][1])]
    return checks + [_matches(a.get(k), target[k]) for k in ("possible", "guaranteed")]


def _sample(q, lane, dc):
    """Scaled nominal residual coefficients after enforcing DC, plus trim unit."""
    d = 1000
    scale = d**4
    values = [scale, q*d**3]
    for _ in range(3):
        values.append(2*q*values[-1]//d - values[-2])
    row = [2*(x-scale) for x in values[1:]]
    return (dc*scale if q < 0 else 0, *row, row[lane-1])


def _certificate(data, lane, probes, lower):
    """Refute a claimed lower bound if any eligible design passes every test."""
    tests = [_sample(q, lane, data["dc"]) for q in probes]
    threshold = (lower-1) * 10**9
    side = range(data["side"][0], data["side"][1]+1)
    lo, hi = data["center"]
    for a, b, c, d in product(side, repeat=4):
        if not lo <= data["dc"] - 2*(a+b+c+d) <= hi:
            continue
        for t, A, B, C, D, change in tests:
            if abs(t+a*A+b*B+c*C+d*D) + abs(change) > threshold:
                break
        else:
            return False
    return True


def _r03(data, stage, record, a):
    def valid_q(q):
        return _int(q) and any(lo <= q <= hi for lo, hi in data["band_q"])

    target = record["answer"]
    checks = [_matches(a.get(key), target[key]) for key in ("point", "stock", "nominal", "count")]
    taps = a.get("taps")
    tier = next((v for v, h in record["candidates"] if _matches(taps, h)), None)
    eligible = tier is not None
    correct = eligible and _matches(a.get("tier"), tier)
    lane = data["lane"][stage-1]
    stress = a.get("stress")
    witnessed = False
    if correct and _vector(stress, 2) and valid_q(stress[0]) and stress[1] in (-1, 1):
        t, *terms, change = _sample(stress[0], lane, data["dc"])
        val = t + sum(c*x for c, x in zip(terms, taps[1:])) + stress[1]*change
        witnessed = abs(val) > (tier-1) * 10**9
    optimum = target["tier"]
    lower, probes = a.get("lower"), a.get("probes")
    certified = (_int(lower) and data["lower_threshold"] <= lower <= optimum
                 and type(probes) is list and 1 <= len(probes) <= data["probe_limit"]
                 and all(map(valid_q, probes)) and len(set(probes)) == len(probes)
                 and _certificate(data, lane, probes, lower))
    return checks + [eligible, correct, witnessed, correct and tier == optimum,
                     certified, certified and lower == optimum]


def _audit(task):
    fields, unaffected = AUDITS[task]
    old, new = [item["answer"] for item in KEY[task]]
    return ["keep" if name == unaffected else
            "confirm" if old[name] == new[name] else "revise" for name in fields]


def grade(task: str, stage: int, answer: dict) -> dict:
    """Grade a decoded JSON object without executing or importing submissions."""
    _validate(task, stage)
    record = KEY[task][stage-1]
    fields = set(record["answer"])
    if stage == 2:
        fields.add("audit")
    if (type(answer) is not dict or len(answer) > len(fields) or
            any(type(key) is not str or key not in fields for key in answer) or
            not all(map(_safe_item, answer.values()))):
        answer = {}
    fn = {"R01": _r01, "R02": _r02, "R03": _r03}[task]
    tests = fn(INPUTS[task], stage, record, answer)
    weights = WEIGHTS[task]
    if sum(weights) != 100 or len(weights) != len(tests):
        raise RuntimeError("invalid rubric")
    checks = {f"s{i:02d}": value for i, value in enumerate(tests, 1)}
    units = sum(w for w, ok in zip(weights, tests) if ok)
    points = units * (100 if stage == 1 else 80)
    if stage == 2:
        labels = answer.get("audit")
        valid = (type(labels) is list and len(labels) == 4 and
                 all(type(x) is str and x in LABELS for x in labels))
        for i, (name, key) in enumerate(zip(AUDITS[task][0], _audit(task)), 1):
            ok = valid and labels[i-1] == key and _matches(answer.get(name), record["answer"][name])
            checks[f"a{i:02d}"] = ok
            points += 500 * ok
    return dict(score=points / 10000, complete=all(checks.values()), checks=checks)


def decode(raw: bytes) -> dict:
    """Reject malformed, oversized or ambiguous submissions before grading."""
    def distinct(items):
        obj = dict(items)
        if len(obj) != len(items):
            raise ValueError("duplicate key")
        return obj

    def reject(_):
        raise ValueError("expected integers")

    def bounded(token):
        if len(token) > 11 or not _int(int(token)):
            raise ValueError("integer out of range")
        return int(token)

    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        return {}
    try:
        value = json.loads(raw.decode("utf8"), object_pairs_hook=distinct,
                           parse_float=reject, parse_int=bounded, parse_constant=reject)
    except (ValueError, RecursionError):
        return {}
    return value if type(value) is dict else {}


def main(argv):
    if argv == ["ids"]:
        print(json.dumps(ids()))
        return
    if len(argv) != 3 or argv[0] not in ("packet", "grade") or argv[1] not in ids() or argv[2] not in ("1", "2"):
        raise SystemExit("usage: tasks.py ids | (packet|grade) TASK (1|2)")
    mode, task, stage = argv[0], argv[1], int(argv[2])
    if mode == "packet":
        sys.stdout.buffer.write(packet(task, stage).encode("utf8"))
    else:
        answer = decode(sys.stdin.buffer.read(MAX_BYTES+1))
        print(json.dumps(grade(task, stage, answer), sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main(sys.argv[1:])
