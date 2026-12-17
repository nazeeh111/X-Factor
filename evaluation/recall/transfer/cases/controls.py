"""Independent arithmetic and consistency tests. Run as python3 -IBS controls.py."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle


def necklaces(row):
    """Count gap cycles instead of choosing marked positions on the ring."""
    n, k, lo, hi, flip, _ = row
    high = min(hi if hi is not None else n, n-k-(k-1)*lo)

    def generate(total, parts):
        if parts == 1:
            if lo <= total <= high:
                yield (total,)
            return
        for first in range(max(lo, total-(parts-1)*high),
                           min(high, total-(parts-1)*lo)+1):
            for tail in generate(total-first, parts-1):
                yield (first,) + tail

    words = set(generate(n-k, k))
    reps, periodic = set(), set()
    for gaps in words:
        orbit = {gaps[i:]+gaps[:i] for i in range(k)}
        shorter = len(orbit) < k
        if flip:
            orbit |= {v[::-1] for v in orbit}
        reps.add(min(orbit))
        if shorter:
            periodic.add(min(orbit))
    assert n*len(words) % k == 0
    return n*len(words)//k, len(reps), len(periodic)


def spectra(row):
    """First moments of illuminated and dark rates, separately."""
    _, _, _, t, u, lamp, shutter, a, b, _, _ = row
    assert len(lamp) == len(shutter) and all(u*x > t*y for x,y in zip(lamp,shutter))

    def rate(values, duration, start, step):
        return Fraction(sum((start+i*step)*v for i,v in enumerate(values)), duration)

    def net(start, step):
        return rate(lamp, t, start, step) - rate(shutter, u, start, step)

    flux = net(1, 0)
    return str(net(0,1)/flux), net(a,b)/flux, flux*t


def printing(row):
    """Simulate every clock tick using remaining service, without availability times."""
    _, heads, dt, jobs, _ = row
    assert jobs[0][0] == 0 and list(j[0] for j in jobs) == sorted(j[0] for j in jobs)
    n = len(jobs)
    assert all(length > 0 for _,length in jobs)
    work = [0]*n
    finish = [None]*n
    wait = [0]*n
    for tick in range(jobs[-1][0]+sum(j[1] for j in jobs)):
        free = heads - sum(x > 0 for x in work)
        for j,(release,length) in enumerate(jobs):
            if release <= tick and not work[j] and finish[j] is None:
                if free:
                    work[j] = length
                    free -= 1
                else:
                    wait[j] += 1
        for j in range(n):
            if work[j]:
                work[j] -= 1
                if not work[j]:
                    finish[j] = tick + 1
    assert all(x is not None for x in finish)
    return (','.join(map(str, finish)), Fraction(dt*sum(wait), n),
            Fraction(dt*max(finish), 1000), sum(x > 0 for x in wait))


def beats(row):
    """Label every eighth by the identity of the sounding note, or zero for rest."""
    _, _, grouping, bars, durations, _ = row
    assert all(durations) and sum(map(abs,durations)) == sum(grouping)*bars
    tape = [j if span > 0 else 0
            for j,span in enumerate(durations,1) for _ in range(abs(span))]
    mask = ''.join('1' if left == right and left else '0'
                   for left,right in zip(tape,tape[1:]))
    interior = [bar*sum(grouping) + sum(grouping[:j])
                for bar in range(bars) for j in range(len(grouping)) if bar or j]
    hit = sum(mask[p-1] == '1' for p in interior)
    return mask, hit, len(interior), Fraction(hit,bars)


ANALYSIS = {'mathematics':necklaces, 'physics':spectra,
            'engineering':printing, 'musicology':beats}


def check_manifest():
    expected = b"".join(
        f"{sha256((HERE/name).read_bytes()).hexdigest()}  {name}\n".encode("ascii")
        for name in sorted(("README.md", "catalogue.json", "controls.py", "oracle.py")))
    assert (HERE/"SHA256SUMS").read_bytes() == expected, "Manifest does not match the four files"


def validate_check(check):
    assert check["status"] in {"unresolved", "partial", "conditional"}
    keys = {"detail", "status"}
    if check["status"] != "unresolved":
        keys.add("verified_claim")
    if check["status"] == "conditional":
        keys.add("assumptions")
        assert type(check["assumptions"]) is dict and check["assumptions"]
        assert len(json.dumps(check["assumptions"])) <= 350
    assert set(check) == keys
    for name in {"detail", "verified_claim"} & keys:
        assert type(check[name]) is str and check[name].strip() and len(check[name]) <= 350


def check_numbers(kind, row, truth, check):
    """Check the assertion's scientific content against independent results."""
    proof, a, b, *rest = truth
    if kind == "mathematics":
        n,k,lo,hi,flip,_ = row
        bounds = f"{lo} to {hi} pale" if hi is not None else f"at least {lo} pale"
        tokens = [f"{n}-bead ring", f"{k} dark beads", bounds,
                  "rotations and flips" if flip else "rotations only",
                  f"{proof} numbered placements", f"give {a} distinct designs",
                  f"shorter rotational period is {b}."]
    elif kind == "physics":
        color,medium,width,t,u,light,_,anchor,step,unit,_ = row
        tokens = [f"{color} etalon line", f"{medium} in the cell", f"{width} µm slit",
                  f"{len(light)} channels", f"{b} net counts", f"channel {proof}.",
                  f"reference is {a} {unit}."]
        for piece in [f"{u} s shutter", f"to {t} s", f"at {anchor} {unit}", f"by {step} {unit}"]:
            assert piece in check["detail"]
    elif kind == "engineering":
        paper,heads,tick,jobs,_ = row
        tokens = [f"{len(jobs)} {paper} sheets", f"on {heads} printer",
                  f", {rest[0]} sheets wait", f"batch is {a} ms",
                  f"time is {b} s", f"at {tick} ms per tick"]
    else:
        title,voice,grouping,bars,_,_ = row
        tokens = [title, f"{bars}-bar {voice}", "grouped " + "+".join(map(str,grouping)),
                  f"across {a} of {b} interior beat starts", f"per bar is {rest[0]}."]
    assert all(x in check["verified_claim"] for x in tokens), (tokens, check)
    if row[-1]:
        assert check["status"] == "conditional" and check["assumptions"] == {"condition":row[-1]}
    else:
        assert check["status"] == "partial"


def bad_values(valid):
    yield from (True, False, None, [valid], {"value":valid}, "", " " + str(valid))
    if type(valid) is int:
        yield from (valid+1, valid-1, str(valid), float(valid), Fraction(valid))
    else:
        yield from (valid+"0", valid[:-1], valid.encode("ascii"), valid+" ", 0)
        if "/" in valid:
            ratio = Fraction(valid)
            yield from (float(ratio), f"{2*ratio.numerator}/{2*ratio.denominator}")
        elif "," not in valid:
            yield int(valid)


def exercise(attempt):
    code, given = attempt["id"], attempt["certificate"]
    kind, base = oracle.INPUTS[code]
    revised_row = oracle.CORRECTIONS.get(code, base)
    assert ("updated" in attempt) == (revised_row != base)
    assert set(attempt) == ({"id","certificate","check"} |
                            ({"updated"} if revised_row != base else set()))
    assert type(given) in {int,str}
    tests = 0
    for revised,row in [(False,base),(True,revised_row)]:
        event = attempt.get("updated",attempt["check"]) if revised else attempt["check"]
        validate_check(event)
        assert oracle.verdict(code,given,revised) == event
        truth = ANALYSIS[kind](row)
        valid = truth[0]
        assert type(valid) is type(given)
        assert (valid != given) == (event["status"] == "unresolved")
        positive = oracle.verdict(code,valid,revised)
        validate_check(positive)
        check_numbers(kind,row,truth,positive)
        for basis in ([given] if given == valid else [given,valid]):
            for wrong in bad_values(basis):
                assert type(wrong) is not type(basis) or wrong != basis
                response = oracle.verdict(code,wrong,revised)
                validate_check(response)
                if type(wrong) is type(valid) and wrong == valid:
                    assert response == positive
                else:
                    assert response["status"] == "unresolved"
                tests += 1
        # Leave just this observation in the dispatch table and repeat the exact check.
        original,updates = oracle.INPUTS,oracle.CORRECTIONS
        try:
            oracle.INPUTS = {code:original[code]}
            oracle.CORRECTIONS = {code:updates[code]} if code in updates else {}
            assert oracle.verdict(code,given,revised) == event
        finally:
            oracle.INPUTS,oracle.CORRECTIONS = original,updates
        assert oracle.verdict(code,given,revised) == event
    return tests


def main():
    if not __debug__:
        raise SystemExit("Run without optimization so the assertions execute.")
    check_manifest()
    data = json.loads((HERE/"catalogue.json").read_text(encoding="utf-8"))
    assert set(data) == {"runs","questions"}
    seen = set()

    def register(code):
        assert re.fullmatch(r"[a-z][a-z0-9]{11}",code) and code not in seen
        assert code not in {"reader","researchruns"}
        seen.add(code)

    public = defaultdict(set)
    domains = defaultdict(list)
    questions = defaultdict(list)
    attempts = {}
    records = set()
    tests = 0
    for run in data["runs"]:
        assert set(run) == {"id","domain","share","objective","attempts"}
        register(run["id"])
        kind = run["domain"]
        assert kind in ANALYSIS and type(run["share"]) is bool
        assert run["objective"].strip() and 3 <= len(run["attempts"]) <= 6
        domains[kind].append(run)
        for attempt in run["attempts"]:
            code = attempt["id"]
            register(code)
            assert oracle.INPUTS[code][0] == kind
            attempts[code] = attempt
            if run["share"]:
                public[kind].add(code)
            for row in [oracle.INPUTS[code][1]] + ([oracle.CORRECTIONS[code]]
                                                   if code in oracle.CORRECTIONS else []):
                identity = (kind,row[:-1])
                assert identity not in records
                records.add(identity)
            tests += exercise(attempt)

    assert set(attempts) == set(oracle.INPUTS)
    assert set(oracle.CORRECTIONS) == {key for key,item in attempts.items() if "updated" in item}
    assert (len(attempts),len(oracle.CORRECTIONS),len(records)) == (56,8,64)
    assert oracle.verdict(None, 1)["status"] == "unresolved"
    assert oracle.verdict("unknown", 1)["status"] == "unresolved"
    assert oracle.verdict(next(iter(attempts)), 1, revised=1)["status"] == "unresolved"

    retired = {a["check"]["verified_claim"] for a in attempts.values() if "updated" in a}
    current = {key:a.get("updated",a["check"]) for key,a in attempts.items()}
    assert len(retired) == 8 and retired.isdisjoint(c.get("verified_claim") for c in current.values())
    for q in data["questions"]:
        register(q["id"])
        assert set(q)-{"note"} == {"id","domain","objective","targets","justification"}
        assert q["objective"].strip() and q["justification"].strip()
        assert all(len(q.get(name,"")) <= 350 for name in ("objective","justification","note"))
        kind = q["domain"]
        assert kind in ANALYSIS
        questions[kind].append(q)
        targets = q["targets"]
        assert isinstance(targets,list) and 0 <= len(targets) <= 3
        assert len(set(targets)) == len(targets) and set(targets) <= public[kind]
        if len(targets) > 1:
            assert all(current[t]["status"] != "unresolved" for t in targets)
        for id_ in seen:
            assert id_ not in q["objective"] + q.get("note","") + q["justification"]

    assert set(domains) == set(questions) == set(ANALYSIS)
    for kind,runs in domains.items():
        assert len(runs) == 3 and sum(not r["share"] for r in runs) == 1
        batch = [a for r in runs for a in r["attempts"]]
        assert len(batch) == 14 and len(public[kind]) == 11
        assert Counter(a["check"]["status"] for a in batch) == {
            "conditional":4, "partial":8, "unresolved":2}
        changed = [a for a in batch if "updated" in a]
        assert all(a["check"]["status"] == "conditional" and a["id"] in public[kind]
                   for a in changed)
        assert Counter(a["updated"]["status"] for a in changed) == {"partial":1,"unresolved":1}
        assert all(a["updated"].get("verified_claim") != a["check"]["verified_claim"]
                   for a in changed)
        qs = questions[kind]
        assert len(qs) == 16
        sizes = Counter(len(q["targets"]) for q in qs)
        assert sizes[0] == 2 and sizes[1] == 10 and sizes[2]+sizes[3] == 4 and sizes[3] >= 1
        by_run = {a["id"]:r["id"] for r in runs for a in r["attempts"]}
        assert any(len({by_run[t] for t in q["targets"]}) > 1 for q in qs)
        assert {key for q in qs for key in q["targets"]} == public[kind]
        assert sum(any(current[t]["status"] == "unresolved" for t in q["targets"]) for q in qs) == 3
        groups = defaultdict(list)
        for q in qs:
            groups[q["objective"]].append(q)
        pairs = [group for group in groups.values() if len(group)>1]
        assert len(pairs) >= 2
        for pair in pairs:
            assert len(pair) == 2 and len({q["note"] for q in pair if q["note"].strip()}) == 2
            assert set(pair[0]["targets"]) != set(pair[1]["targets"])

    print(f"{len(domains)} domains, {len(data['runs'])} runs, {len(attempts)} attempts, "
          f"{len(oracle.CORRECTIONS)} revisions, {len(data['questions'])} questions")
    print(f"Exact checks in both modes, isolated inputs and {tests} certificate mutations passed.")


if __name__ == "__main__":
    main()
