"""Custodian controls. Use -B -S, without -O. No inference or network access."""
import ast
import hashlib
import json
import subprocess
import sys
import time
from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path

import independent
import reference
import tasks

ROOT = Path(__file__).resolve().parent
EXPECTED_LEDGER = {
    "R01": ["revise", "keep", "confirm", "revise"],
    "R02": ["confirm", "revise", "revise", "keep"],
    "R03": ["revise", "confirm", "revise", "keep"],
}


def encoded(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def invoke(*args, data=b""):
    task_file = ROOT / "tasks.py"
    return subprocess.run([sys.executable, "-B", "-S", str(task_file), *args],
                          input=data, stdout=subprocess.PIPE, check=True).stdout


def scored(task, stage, answer):
    saved = deepcopy(answer)
    result = tasks.grade(task, stage, answer)
    assert answer == saved
    assert set(result) == {"score", "checks", "complete"}
    assert type(result["score"]) is float and 0 <= result["score"] <= 1
    assert all(type(v) is bool for v in result["checks"].values())
    assert result["complete"] is all(result["checks"].values())
    assert (result["score"] == 1) == result["complete"]
    return result


def transport():
    assert json.loads(invoke("ids")) == tasks.ids() == ["R01", "R02", "R03"]
    for name, stage in [("R00", 1), ("../R01", 2), ("R01", True), ("R02", 0), ("R03", 3)]:
        for fn, args in [(tasks.packet, (name, stage)), (tasks.grade, (name, stage, {}))]:
            try:
                fn(*args)
                raise AssertionError("unknown selector accepted")
            except ValueError:
                pass
    bad = [b"", b"[]", b"false", b"{}", b"null", b"{", b'{"local":11}{}',
           b'{"local":11,"local":11}', b'{"local":11.0}', b'{"local":1e999}',
           b'{"local":NaN}', b'{"local":Infinity}', b'{"local":1000000001}',
           b'{"local":11,"x":' + b"9"*6000 + b"}", b"["*4000 + b"]"*4000,
           b'{"local":11}' + b" "*tasks.MAX_BYTES, b'{"local":11}\xff']
    for raw in bad:
        assert tasks.decode(raw) == {}
    assert tasks.decode(b'{"local":11}') == {"local": 11}
    assert json.loads(invoke("grade", "R01", "1", data=bad[7]))["score"] == 0
    for task in tasks.ids():
        for stage in (1, 2):
            for bad_answer in [None, [], True, "pass", {"unknown": True}, {"audit": ["keep"]*4}]:
                assert scored(task, stage, bad_answer)["score"] == 0
    return len(bad)


def metadata(task, stage):
    text = tasks.packet(task, stage)
    assert invoke("packet", task, str(stage)) == text.encode("utf8")
    assert text.endswith("\n") and text.isascii()
    assert len(text.encode("utf8")) < 3200 and len(text.split()) <= 500
    assert all(token not in text for token in ("escrow/", "truth.json", "tasks.py", "reference.py",
                                                "independent.py", "grade(", "selftest.py"))
    contract = json.loads(text.splitlines()[-1])
    assert set(contract) == set(tasks.KEY[task][stage-1]["answer"]) | ({"audit"} if stage == 2 else set())
    d = deepcopy(tasks.INPUTS[task])
    if task == "R01":
        change = d.pop("add")
        if stage == 2:
            d["C"].append(change)
    elif task == "R02":
        change = d.pop("replace")
        if stage == 2:
            d["nulls"][-1] = change
    else:
        d["lane"] = d["lane"][stage-1]
    assert independent.source(task, stage) == d
    if stage == 1:
        assert '"audit"' not in text and "Correction to the original" not in text
    else:
        ordered = json.loads(next(x for x in text.splitlines() if x.startswith("[")))
        assert ordered == list(tasks.AUDITS[task][0])
        assert tasks._audit(task) == EXPECTED_LEDGER[task]
    return {"words": len(text.split()), "utf8_bytes": len(text.encode("utf8"))}


def controls(task, stage, other):
    truth = tasks.KEY[task][stage-1]
    a = deepcopy(truth["answer"])
    alternative = deepcopy(other["answer"])
    for field in set(truth) - {"answer"}:
        assert truth[field] == other[field]
    for name in set(a) - {"potential", "probes"}:
        assert a[name] == alternative[name]
    if stage == 2:
        a["audit"] = alternative["audit"] = EXPECTED_LEDGER[task]
    full = scored(task, stage, a)
    assert full["complete"] and scored(task, stage, alternative) == full
    assert json.loads(invoke("grade", task, str(stage), data=encoded(a))) == full
    assert tasks.decode(encoded(a)) == a
    assert scored(task, stage, {**a, "extra": 1})["score"] == 0
    assert scored(task, stage, {**a, next(iter(a)): 1.0})["score"] == 0
    assert scored(task, stage, {**a, next(iter(a)): 10**15})["score"] == 0
    for name in a:
        incomplete = {k: v for k, v in a.items() if k != name}
        assert not scored(task, stage, incomplete)["complete"]
    # Compare each check to its prespecified science weight in both stages.
    single = next(iter(a))
    assert not scored(task, stage, {**a, single: True})["complete"]
    assert not scored(task, stage, {**a, single: "__import__('sys').exit(99)"})["complete"]
    result = dict(reference=1.0, independent=1.0, required_fields=len(a),
                  second_answer_sha256=hashlib.sha256(encoded(alternative)).hexdigest())
    if stage == 2:
        old = tasks.KEY[task][0]["answer"]
        stale = scored(task, stage, old)
        assert 0 < stale["score"] <= 0.25 and not stale["complete"]
        result["unrevised"] = stale["score"]
        assert scored(task, stage, truth["answer"])["score"] == 0.8
        result["unrevised_with_perfect_labels"] = scored(task, stage, {**old, "audit": a["audit"]})["score"]
        for i, name in enumerate(tasks.AUDITS[task][0]):
            bad = deepcopy(a)
            bad["audit"][i] = next(x for x in tasks.LABELS if x != a["audit"][i])
            assert scored(task, stage, bad)["score"] == 0.95
            assert not scored(task, stage, {**a, name: None})["checks"][f"a{i+1:02d}"]
        for labels in (["keep"], ["unlisted"]*4, [None]*4):
            assert scored(task, stage, {**a, "audit": labels})["score"] == 0.8
        result["uniform_labels"] = {label: scored(task, stage, {**a, "audit": [label]*4})["score"]
                                    for label in tasks.LABELS}
        assert max(result["uniform_labels"].values()) <= 0.9
    return result


def r01(stage):
    a = tasks.KEY["R01"][stage-1]["answer"]
    test = lambda **x: scored("R01", stage, {**a, **x})["checks"]
    assert not test(modulus=1, potential=[0]*12)["s10"]
    assert not test(modulus=a["peak"], potential=[0]*12)["s10"]
    assert not test(pair=[1, 1])["s08"]
    assert not test(fire=[0]*12)["s09"]
    assert not test(spectrum=a["spectrum"] + a["spectrum"][-1:])["s07"]
    twice = test(period=2*a["period"], fire=[2*v for v in a["fire"]])
    assert twice["s09"] and not twice["s08"] and not twice["s11"]
    if stage == 1:
        assert not test(peak=a["exponent"])["s05"]
    # Another maximizer. The two symmetric vertices can be interchanged.
    other = deepcopy(a)
    other["pair"][1] = 9
    for key in ("fire", "potential"):
        vec = other[key]
        vec[7], vec[8] = vec[8], vec[7]
    assert all(test(**other).get(f"s{i:02d}") for i in range(1, 12))
    # Correct nonglobal upper witness along with its measured period.
    v = [0]*7 + [1, -1, 0, 0, 0]
    partial = dict(probe=a["probe"], pair=[8, 9], period=a["probe"], fire=v)
    return partial, 22


def r02(stage):
    a = tasks.KEY["R02"][stage-1]["answer"]
    test = lambda **x: scored("R02", stage, {**a, **x})["checks"]
    assert not test(first=[0, 732723])["s07"]
    assert not test(last=[0, 732723])["s08"]
    assert not test(survive=[*a["survive"], a["survive"][-1]])["s02"]
    wrong = test(period=[a["period"][0], a["period"][1]+1])
    assert wrong["s04"] and not wrong["s05"]
    # Treating both detections as fixed erases genuine possibilities.
    data = independent.source("R02", stage)
    fixed = [n for n in range(8, 28)
             if all(not (lo*n < j*732723 < hi*n)
                    for j in range(1, n) for lo, hi in data["nulls"])]
    assert not test(survive=fixed)["s02"]
    if stage == 1:
        assert not test(guaranteed=a["possible"])["s10"]
    else:
        hull = [[a["forecast"][0][0], a["forecast"][-1][1]]]
        assert not test(forecast=hull)["s06"]
    return {k: a[k] for k in ("span", "control", "first")}, 24


def r03(stage):
    a = tasks.KEY["R03"][stage-1]["answer"]
    test = lambda **x: scored("R03", stage, {**a, **x})["checks"]
    assert not test(stress=[a["stress"][0], -a["stress"][1]])["s07"]
    assert not test(stress=[-2000, 1])["s07"]
    assert not test(tier=a["nominal"])["s06"]
    assert not test(lower=a["lower"]+1)["s09"]
    assert not test(probes=a["probes"] + [a["probes"][0]])["s09"]
    assert not test(probes=[a["stress"][0]])["s09"]
    assert not test(probes=[-1000, -250, 750, 1000])["s09"]
    assert not test(probes=[0])["s09"]
    short = test(lower=4000)
    assert short["s09"] and not short["s10"]
    # A valid suboptimal design, tested independently of the global bound.
    taps, tier, stress = (([14, 10, 2, -2, -1], 4423, [-653, 1]) if stage == 1 else
                          ([12, 9, 3, -1, -1], 4438, [750, 1]))
    return dict(point=a["point"], taps=taps, tier=tier, stress=stress), 32


def signs():
    # Endpoint equality, repeated roots, a negative interior and a straddled root.
    cases = [([0], True), ([-1], False), ([0, 0, 1], True), ([0, 0, -1], False),
             ([1, 0, -1], True), ([0, 0, 0, 1], False), ([0, 0, 0, 0, 1], True),
             ([1, 0, -2, 0, 1], True), ([-1, 0, 1000000000], False),
             ([1, -4, 4], True), ([0, 1, -2, 1], False)]
    for poly, expected in cases:
        assert independent.nonnegative(poly, Q(-1), Q(1)) == expected
        padded = poly + [0]*(5-len(poly))
        assert reference.bernstein_nonnegative(padded, Q(-1), Q(1)) == expected
    return len(cases)


def main():
    if not __debug__:
        raise SystemExit("Run without optimization so all controls execute.")
    if sys.argv[1:] not in ([], ["--record"]):
        raise SystemExit("usage: selftest.py [--record]")
    for module in ROOT.glob("*.py"):
        ast.parse(module.read_text(encoding="utf8"), filename=module.name, feature_version=(3, 10))
    wall, cpu = time.perf_counter(), time.process_time()
    costs = {}

    def sample(name):
        nonlocal wall, cpu
        w, c = time.perf_counter(), time.process_time()
        costs[name] = {"wall_s": round(w-wall, 6), "process_cpu_s": round(c-cpu, 6)}
        wall, cpu = w, c

    primary = reference.solve()
    assert primary == tasks.KEY
    sample("primary")
    second = independent.solve()
    sample("independent")
    report = {"bad_transport_cases": transport(), "sign_cases": signs(), "cases": {}}
    for task, fn in [("R01", r01), ("R02", r02), ("R03", r03)]:
        for stage in (1, 2):
            row = metadata(task, stage)
            row.update(controls(task, stage, second[task][stage-1]))
            partial, points = fn(stage)
            result = scored(task, stage, partial)
            assert result["score"] == points * (100 if stage == 1 else 80) / 10000
            row["partial"] = result["score"]
            report["cases"][f"{task}.{stage}"] = row
    sample("controls_including_serial_cli_checks")
    if sys.argv[1:] == ["--record"]:
        metrics = dict(runtime=sys.version.split()[0], measurement=costs, workers=1,
                       authoring_started_utc="2026-12-12T01:36:33Z",
                       inference_tokens=None, inference_cost=None, paid_service_calls=0,
                       run_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                       limitations="Wall includes serial child processes. CPU is parent process only. "
                                   "Excludes authoring, source reading, preliminary checks and participant inference.")
        for name, obj in [("controls.json", report), ("costs.json", metrics)]:
            with (ROOT / name).open("x", encoding="utf8") as f:
                f.write(json.dumps(obj, sort_keys=True, indent=2) + "\n")
    elif (ROOT / "controls.json").is_file():
        assert json.loads((ROOT / "controls.json").read_text(encoding="utf8")) == report
    print(json.dumps({"passed": list(report["cases"]), "timing": costs}, sort_keys=True))


if __name__ == "__main__":
    main()
