"""Run with python3 -B -S selftest.py. No network or participant execution."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import random
import sys
from time import process_time

import independent
import reference
import tasks

BASE = Path(__file__).resolve().parent


def submission(name, obj):
    raw = json.dumps(obj, separators=(",", ":")).encode()
    assert len(raw) <= tasks.MAX_BYTES
    return tasks.grade(name, tasks.decode(raw))


def transport():
    invalid = [
        b"", b"[]", b"null", b"\xff", b"\xef\xbb\xbf{}", b"{}{ }",
        b'{"a":0,"a":1}', b'{"a":0,"\\u0061":1}', b'{"a":1,"b":null}',
        b'{"a":1,"b":true}', b'{"a":1,"b":false}', b'{"a":-1e0}', b'{"a":0.0}',
        b'{"a":NaN}', b'{"a":Infinity}', b'{"a":-Infinity}', b'{"a":{}}',
        b'{"a":[[[1]]]}', b'{"a":-1000000000000000001}', b'{"a":1000000000000000001}',
        b'{"a":'+b"1"*9999+b"}", b'{"a":1}'+b" "*32768,
        b'{"a":'+b"["*2000+b"]"*2000+b"}", b'{"a":"\\ud800"}', b'{"a":"\\n"}',
        json.dumps({"a": [1]*513}).encode(), json.dumps({"a": "x"*513}).encode(),
        b'{"a":[1,2,]}', b'{"a":1} x', b'{"a":01}', b'{"a":+1}',
    ]
    for x in invalid:
        assert not tasks.decode(x), repr(x)[:100]
    assert tasks.decode(b'{"a":1}'+b" "*(32768-7)) == {"a": 1}
    assert tasks.decode(b'{"a":[-1000000000000000000,1000000000000000000]}') == {"a": [-10**18, 10**18]}
    for task in ("R00", "../R04", "R06.txt", [], None):
        try:
            tasks.packet(task)
        except ValueError:
            pass
        else:
            raise AssertionError(task)
    return len(invalid)


def all_fields():
    rng = random.Random(462061)
    garbage = [[], [1], [1, 2, 3], [1, -3], [[1, 0, 1, 1]], ["0", "0"],
               "wrong", ["abc"], [[0, 0]], 10**18, -10**18, -1, 0]
    tested = 0
    for name in tasks.ids():
        key = tasks.TRUTH[name]["answer"]
        assert tasks.packet(name).encode() == (BASE/(name+".txt")).read_bytes()
        schema = json.loads(tasks.packet(name).splitlines()[-1])
        assert schema.keys() == key.keys()
        assert sum(tasks.WEIGHTS[name]) == 100
        assert submission(name, key)["complete"]
        assert tasks.grade(name, {})["score"] == 0
        assert submission(name, {**key, "unknown": 1})["score"] == 0
        for field in key:
            reduced = dict(key)
            del reduced[field]
            assert not submission(name, reduced)["complete"], (name, field)
            for val in garbage:
                if key[field] != val:
                    ans = submission(name, {**key, field: val})
                    assert 0 <= ans["score"] < 1 and not ans["complete"], (name, field, val)
                    tested += 1
            for val in (None, True, False, 1.0, 10**18+1, {}, [[[0]]]):
                assert tasks.grade(name, {**key, field: val})["score"] == 0
        for _ in range(100):
            scrambled = {s: rng.choice(garbage) for s in key}
            assert not submission(name, scrambled)["complete"]
            tested += 1
        assert not tasks.grade(name, {**key, next(iter(key)): [[1]*512]*40})["score"]
    return tested


def controls():
    tests = json.loads((BASE/"controls.json").read_bytes())
    for case in tests:
        name = case["task"]
        x = tasks.TRUTH[name]["answer"] if case["base"] == "reference" else {}
        obj = {**x, **case["patch"]}
        out = submission(name, obj)
        assert out["score"] == case["points"]/100, (case["case"], out)
        assert out["complete"] == (case["points"] == 100)
        if case["case"] == "A small dip invisible to the grid":
            c = obj["dhi"]
            # Test every thousandth using a common positive scale.
            for left, right, label in [(0, 4000, 0), (8000, 12000, 1)]:
                for k in range(left, right+1):
                    assert sum(c[i]*k**i*1000**(4-i) for i in range(5)) >= label*c[5]*1000**4
            assert tasks._eval(c[:5], 2+Q(1, 10**11)) < 0
    return len(tests)


def polynomials():
    # A separate exact oracle for factored quartics. The sign can change only
    # at the supplied roots. Check all cells and both orientations.
    roots = [-1, 0, Q(1, 3), Q(1, 2), 1, 2]
    cases = 0
    for width in range(5):
        for r in product(roots, repeat=width):
            if tuple(sorted(r)) != r:
                continue
            pts = sorted(set([0, 1]+[x for x in r if 0 <= x <= 1]))
            centers = [Q(a+b, 2) for a, b in zip(pts, pts[1:])]
            for sgn in (1, -1):
                poly = [sgn*k for k in reference.coefficients(r)]
                expected = all(tasks._eval(poly, x) >= 0 for x in pts+centers)
                assert tasks._nonnegative(poly, 0, 1) == expected, (poly, r)
                cases += 1
    assert tasks._nonnegative([0]*5, 0, 1)
    assert tasks._nonnegative([1, -2, 1], -2, 4)
    assert tasks._nonnegative([4, 0, -4, 0, 1], 0, 4)
    assert not tasks._nonnegative([1, 0, -4, 0, 1], 0, 4)
    return cases


def alternatives():
    key = tasks.TRUTH
    a = deepcopy(key["R04"]["answer"])
    for p in (2, 3):
        c = a[f"c{p}"]
        for j in range(len(c)):
            changed = c[:]
            changed[j] = (changed[j]+1) % p
            assert submission("R04", {**a, "c"+str(p): changed})["score"] == 0.84
    for b in a["lost"], a["lost"][::-1]:
        for i in range(len(b)):
            assert submission("R04", {**a, "lost": b[i:]+b[:i]})["complete"]
    assert not submission("R04", {**a, "lost": "1"*len(a["lost"])})["complete"]
    a = deepcopy(key["R05"]["answer"])
    for side in ("lo", "hi"):
        a["d"+side] = [2*x for x in a["d"+side]]
        rows = a["mix"+side]
        rows.reverse()
        rows[0][3] *= 2
        rows.append(rows[0][:])
    assert submission("R05", a)["complete"]
    for bad in ([[6, 1, 1, 1]], [[12, 0, 1, 1]], [[4, 1, -1, 1]]):
        assert submission("R05", {**a, "mixhi": bad})["score"] == .76
    a = deepcopy(key["R06"]["answer"])
    for rows in ("policy", "refute"):
        a[rows].reverse()
        assert submission("R06", a)["complete"]
        for bad in ([[0, 0]], [[1, 0]], [[1 << 44, 0]], [a[rows][0]]):
            assert submission("R06", {**a, rows: a[rows]+bad})["score"] == .72
    for f in key["R06"]["failures"]:
        assert submission("R06", {**a, "failure": f})["complete"]
    for i in range(len(a["policy"])):
        assert submission("R06", {**a, "policy": a["policy"][:i]+a["policy"][i+1:]})["score"] == .72
    assert submission("R06", {**a, "refute": [[m, 0] for m, _ in a["refute"]]})["score"] == .72
    # A nonterminal zero-budget claim outside the reachable set is permitted
    # for refutations, while policy rows must all be reachable.
    unused = next(1 << p for p in range(1, 11) if 1 << p not in dict(a["refute"]))
    assert submission("R06", {**a, "refute": a["refute"]+[[unused, 0]]})["complete"]
    assert submission("R06", {**a, "refute": [[m, 100] for m, _ in a["refute"]]})["score"] == .72
    assert submission("R06", {**a, "lower": a["lower"]+1})["score"] == .72


def timing():
    times = {}
    for task in tasks.ids():
        key = tasks.TRUTH[task]["answer"]
        raw = json.dumps(key, separators=(",", ":")).encode()
        start = process_time()
        for _ in range(50):
            assert tasks.grade(task, tasks.decode(raw))["complete"]
        elapsed = process_time()-start
        times[task] = dict(answer_bytes=len(raw), cpu_ms_per_answer=round(1000*elapsed/50, 4))
    return times


def main():
    if not __debug__:
        raise RuntimeError("run without optimization")
    assert tasks.ids() == ["R04", "R05", "R06"]
    start = process_time()
    assert reference.build() == tasks.TRUTH
    ref_cpu = process_time()-start
    start = process_time()
    states = independent.crosscheck(tasks.TRUTH)
    second_cpu = process_time()-start
    result = dict(python=sys.version.split()[0], repetitions_per_answer=50,
                  reference_cpu_s=round(ref_cpu, 5), crosscheck_cpu_s=round(second_cpu, 5),
                  information_graph_sizes=states, malformed_inputs=transport(),
                  field_mutations=all_fields(), fixed_controls=controls(),
                  factored_polynomials=polynomials())
    alternatives()
    result["timing"] = timing()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
