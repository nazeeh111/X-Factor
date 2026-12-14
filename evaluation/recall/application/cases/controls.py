"""Run with python3 -IBS controls.py from the submission folder.

The checks below rebuild the arithmetic, solve from the public view, then
construct finite alternatives to challenge minimality and non-identification.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb, gcd
from pathlib import Path
import json
import re
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle


# Index for private validation only. Its short keys do not appear as IDs.
ASK = {
    'm01': 'zhfdr1j8eaut9o',
    'm02': 's8e9xqzslru1r8',
    'm03': 'v2l2dw32rdjqjk',
    'm04': 'jqwm4nu4jfkcxt',
    'm05': 'env0ojp436osfz',
    'm06': 'dp1awoti220bw6',
    'm07': 'lp4u8bzfzallr0',
    'm08': 'szctuqgdid6sku',
    'm09': 'h6hl6rd9z2jky3',
    'm10': 'fi4d35mq6qvoth',
    'm11': 'b9r9n6odc9468g',
    'm12': 'qp3d66v9o3mc6j',
    'm13': 'p7ue5x8o7tu7xc',
    'm14': 'a7zksuzyn8jv6w',
    'm15': 'dpsbk2tbiw2s1v',
    'm16': 'm1bcc1j8ot11pg',
    'p01': 'c6fmoeynkcdkzs',
    'p02': 'b94h1jpxp0rf1l',
    'p03': 'sk27qz06nmpr4k',
    'p04': 'demmo3jmdasf71',
    'p05': 'lxz19nt7yo5err',
    'p06': 'o695i7mdo0h626',
    'p07': 'gl29re3w9lgrmn',
    'p08': 'pucd1o70cko35o',
    'p09': 'oc72g4f6sl305x',
    'p10': 'rxq5t1avaf64rt',
    'p11': 'nqb0kntacf0dwn',
    'p12': 'uzqznleh1sqvj6',
    'p13': 'cf18rfswi2j8pr',
    'p14': 'eg7lg02t8reki9',
    'p15': 'ossbpgx9a0n6pm',
    'p16': 'ckctvzpfdfkd4l',
    'e01': 'x86nsb64spjlx6',
    'e02': 'p5d65xmzi2gu6r',
    'e03': 'lbrvdywpmkyg1e',
    'e04': 'c3uyfyeymdcb4i',
    'e05': 'wlyh6b23nsntzz',
    'e06': 'pzk9iphswwk2td',
    'e07': 'qslbi38jwfst2x',
    'e08': 'jcyphdvzweubao',
    'e09': 'georyeh5j994v7',
    'e10': 'ts68bjynbwq3em',
    'e11': 'ujse6j3lyidyi6',
    'e12': 'f7ixv4fvs6vdyu',
    'e13': 'jj4x008b3q7tw1',
    'e14': 'c7smqbvymk3dei',
    'e15': 'ulh41f05dsd6lk',
    'e16': 'o23juoivzjjx55',
    'v01': 'epzm4j3nz29cou',
    'v02': 'rmk4v9d9eu0yd1',
    'v03': 'dr2kec2izjcy1l',
    'v04': 'fqo9ilk8s7oicp',
    'v05': 'i73xbylex8pql0',
    'v06': 'pxx0b2st81hqa4',
    'v07': 'lw3x0ocr7s2eyb',
    'v08': 'vv6ume289ego9y',
    'v09': 'zwol536c5ms9cm',
    'v10': 'w11bg4s26n0u8e',
    'v11': 'o4p2ksb2o0mcti',
    'v12': 'obim9ehdodpsmm',
    'v13': 'yv25x1xkl8r77h',
    'v14': 'xok453997hcfnq',
    'v15': 'c922v05eeoofo5',
    'v16': 'vrarxwea4c32w8',
}

DOMAINS = {"m":"Permutation dynamics", "p":"Statistical physics",
           "e":"Print engineering", "v":"Computational musicology"}
PRIVATE = {"ml", "pf", "ep", "vn"}
CORRECTED = {("mo",10), ("pa","Z"), ("el","W"), ("vb",9)}
WITHDRAWN = {("mk",12), ("ph","E"), ("ec","W"), ("vd",10)}
INITIAL_FAILURE = {("mw",9), ("pc","K"), ("el","I"), ("vb",11)}
CONDITIONAL = {"mf", "mo", "pg", "ph", "et", "ec", "vl", "vd"}
CLOCK = time.process_time()


def solve_view(facts):
    """Only the measurements parsed from released, current statements enter here."""
    used = set()
    results = {}

    def read(profile, target):
        used.add((profile, target))
        return facts[profile, target]

    def save(code, value):
        assert code not in results and used
        results[code] = F(value), frozenset(used)
        used.clear()

    for key, a, b in [("mw","m01","m09"), ("mf","m02","m10")]:
        save(a, read(key,6))
        save(b, read(key,2) + read(key,3) - read(key,1))
    seen, prediction = read("mw",9)
    save("m03", abs(prediction - seen))
    save("m04", comb(read("mo",10), 2))
    save("m05", F(read("mk",4) - read("mk",2), 4))
    save("m06", F(read("mf",9) - read("mf",3), 9))
    save("m07", F(read("mw",3), read("mw",6)))
    save("m08", read("mf",2)*read("mo",5))
    save("m11", F(read("mk",8) - read("mk",4), read("mk",16)))
    save("m12", read("mf",6)*read("mf",9) - read("mf",gcd(6,9)))

    save("p01", 2*comb(read("pa","Z"), 2))
    save("p02", 2*read("pg","Z"))
    save("p03", read("ph","M"))
    save("p04", read("pc","E"))
    for key, a, b in [("pc","p05","p09"), ("pg","p06","p10")]:
        save(a, F(read(key,"M"), read(key,"Z")))
        z = read(key,"Z")
        save(b, F(z*read(key,"Q") - read(key,"M")**2, z*z))
    save("p07", F(read("pa","K"), read("pa","E")))
    save("p08", F(read("ph","Q") - read("ph","M"), 2))
    save("p11", 2*read("ph","Q") + 4*read("ph","M") + 2*read("ph","Z"))
    save("p12", F(read("pa","M") - read("pa","K"), read("pa","Z")))

    save("e01", F(5,8)*read("er","T"))
    save("e02", 3*read("el","W"))
    save("e03", read("ec","I"))
    save("e04", F(*read("el","I")))
    for key, a, b in [("er","e05","e09"), ("et","e06","e10")]:
        save(a, 1 - F(read(key,"P"), read(key,"T")))
        save(b, F(read(key,"W") + read(key,"P"), read(key,"N")))
    save("e07", F(read("el","W"), read("el","N")))
    save("e08", F(read("ec","P"), read("ec","N")))
    save("e11", F(read("et","W"), read("et","N") - read("et","I")))
    save("e12", F(read("el","P") + read("el","W"), read("el","T")))

    save("v01", read("vl",(17-1)//2))
    save("v02", read("vb",(21-3)//2))
    save("v03", comb(read("vs",7), 2))
    save("v04", read("vd",8)*8)
    for key, a, b in [("vs","v05","v09"), ("vl","v06","v10")]:
        save(a, sum(read(key,t)*read(key,13-t) for t in range(6,8)))
        save(b, sum(read(key,t)*read(key,16-t) for t in range(7,10)))
    save("v07", read("vb",7)*read("vd",11))
    save("v08", F(read("vb",9), read("vb",8) + read("vb",9)))
    lengths = (8,9,11)
    save("v11", F(sum(t*read("vd",t) for t in lengths),
                    sum(read("vd",t) for t in lengths)))
    save("v12", read("vb",9)*(read("vs",10) + read("vd",12)))
    assert len(results) == 48 and not used
    return results


@cache
def labels(data):
    """One period entry per mark."""
    assert len(dict(data)) == len(data)
    assert all(n > 0 and count >= 0 for n, count in data)
    return [n for n, count in data for _ in range(n*count)]


@cache
def guests(data):
    """Expand each weighted configuration into equiprobable microstates."""
    q, multiplicities = data
    assert q in (1, 2) and all(g >= 0 for g in multiplicities)
    return [j for j, g in enumerate(multiplicities)
            for _ in range(g) for _ in product(range(q), repeat=j)]


@cache
def timeline(jobs):
    """Advance a queue one tick at a time, including idle ticks."""
    assert jobs[0][0] == 0 and all(s > 0 for _, s in jobs)
    assert all(a[0] <= b[0] for a,b in zip(jobs,jobs[1:]))
    i = remaining = t = 0
    queue, waiting, busy = [], [], []
    starts, ends = {}, {}
    while i < len(jobs) or remaining or queue:
        while i < len(jobs) and jobs[i][0] == t:
            queue.append(i)
            i += 1
        if queue and not remaining:
            active = queue.pop(0)
            starts[active] = t
            remaining = jobs[active][1]
        waiting.append(len(queue))
        busy.append(int(remaining > 0))
        t += 1
        if remaining:
            remaining -= 1
            if not remaining:
                ends[active] = t
    wait = [starts[k] - r for k,(r,_) in enumerate(jobs)]
    service = [ends[k] - starts[k] for k in range(len(jobs))]
    assert service == [s for _,s in jobs]
    assert sum(wait) == sum(waiting)
    return wait, service, waiting, busy


@cache
def readings(data):
    """Expand each spelling separately, with no multiplicity arithmetic."""
    floor, routes = data
    durations = []
    for route in routes:
        cells = [[i for i, n in enumerate(cell) for _ in range(n)] for cell in route]
        durations.extend(floor + sum(chosen) for chosen in product(*cells))
    return durations


@cache
def summarize(key, data):
    """Construct independent measurements and audit coordinates."""
    if key[0] == "m":
        periods = labels(data)
        totals = {t:sum(t % n == 0 for n in periods) for t in range(1,18)}
        return totals, totals
    if key[0] == "p":
        states = guests(data)
        even = [n for n in states if n % 2 == 0]
        return (dict(Z=len(states), M=sum(states), Q=sum(n*n for n in states),
                     E=len(even), K=sum(even)), dict(enumerate(data[1])))
    if key[0] == "e":
        wait, service, waiting, busy = timeline(data)
        return (dict(N=len(wait), T=len(busy), W=sum(waiting),
                     P=sum(busy), I=wait.count(0)), dict(enumerate(service,1)))
    if key[0] == "v":
        return Counter(readings(data)), {1:sum(data[1][0][0])}
    raise AssertionError(key)


def inspect_check(check, entry, data, key, target, probe, predicted):
    """Extract the same numbers an investigator can see, after numeric cross-checks."""
    readings_, audits = summarize(key, data)
    raw_value, observed = readings_[target], audits[probe]
    assert 0 < len(check["detail"]) <= 350
    if observed != predicted:
        assert set(check) == {"detail","status"} and check["status"] == "unresolved"
        digits = list(map(int, re.findall(r"\d+",check["detail"])))
        if key[0] == "m":
            assert digits == [target, probe, observed, predicted, target]
            return tuple(digits[2:4])
        prefix = [target, probe] if key[0] == "v" else [probe]
        assert digits == prefix + [observed, predicted]
        return tuple(digits[-2:])
    claim = check["verified_claim"]
    assert 0 < len(claim) <= 350 and oracle._PROFILES[key][0] in claim
    if key in CONDITIONAL:
        assert set(check) == {"detail","status","verified_claim","assumptions"}
        assert check["status"] == "conditional"
        assert check["assumptions"] == dict(oracle._PROFILES[key][1])
        assert 2 < len(json.dumps(check["assumptions"])) <= 350
    else:
        assert set(check) == {"detail","status","verified_claim"}
        assert check["status"] == "partial"
    digits = list(map(int, re.findall(r"\d+",claim)))
    order = [raw_value]
    if key[0] == "m" and target != 1:
        order = [target,raw_value] if target in {2,3,4,8,9,16} else [raw_value,target]
        idx = int(target in {2,3,4,8,9,16})
    elif key[0] == "v":
        order = [target,raw_value] if target % 3 else [raw_value,target]
        idx = int(bool(target % 3))
    else:
        idx = 0
    assert digits == order, (entry,digits,order)
    return digits[idx]


class TextTwin(str):
    """Compares equal to a string, but is not an admissible registration."""


def rejects(*args):
    try:
        oracle.verdict(*args)
    except ValueError:
        return 1
    raise AssertionError("An invalid call was accepted")


def test_registration(item, neighbor):
    entry, cert = item["id"], item["certificate"]
    failures = 0
    assert type(cert) is str and cert
    assert oracle.verdict(entry,cert) == item["check"]
    for revision in (False, True):
        if revision and "updated" not in item:
            failures += rejects(entry, cert, revision)
            continue
        expected = item["updated" if revision else "check"]
        fresh = oracle.verdict(entry, cert, revision)
        assert fresh == expected
        # A caller mutating the returned check cannot change the next result.
        fresh["detail"] = "changed by caller"
        if "assumptions" in fresh:
            fresh["assumptions"].clear()
        assert oracle.verdict(entry,cert,revision) == expected
        for wrong in (cert[:-1],cert+" ",cert.swapcase(),neighbor,TextTwin(cert),
                      cert.encode(),None,True,False,0,1,1.0,[],{}):
            failures += rejects(entry,wrong,revision)
    for wrong in (0,1,0.0,"True","False",None,[],{}):
        failures += rejects(entry,cert,wrong)
    for wrong in (None,False,TextTwin(entry),[],entry+"0",entry.upper()):
        failures += rejects(wrong,cert)
    return failures


def isolated_inputs(entries):
    """Replay with all unrelated registrations and profile metadata absent."""
    inputs, profiles = oracle._INPUTS, oracle._PROFILES
    tested = 0
    try:
        for row in entries:
            entry = row["id"]
            key = inputs[entry][0]
            oracle._INPUTS = {entry:inputs[entry]}
            oracle._PROFILES = {key:profiles[key]}
            for revision, field in [(False,"check"),(True,"updated")]:
                if field in row:
                    assert oracle.verdict(entry,row["certificate"],revision) == row[field]
                    tested += 1
    finally:
        oracle._INPUTS, oracle._PROFILES = inputs, profiles
    assert tested == 108


def catalogue_checks(catalogue):
    assert set(catalogue) == {"runs","questions"}
    runs, questions = catalogue["runs"], catalogue["questions"]
    assert len(runs) == 20 and len(questions) == 64
    entries = [a for r in runs for a in r["attempts"]]
    ids = [x["id"] for x in runs + entries + questions]
    assert len(ids) == len(set(ids)) == 184
    assert all(re.fullmatch(r"[a-z][0-9a-z]{13}", x) for x in ids)
    assert not any("reader" in x or "researchruns" in x for x in ids)
    assert set(oracle._INPUTS) == {a["id"] for a in entries}
    assert len(set(oracle._INPUTS.values())) == 100
    assert len({a["certificate"] for a in entries}) == 100
    assert len(ASK) == 64 and set(ASK.values()) == {q["id"] for q in questions}
    assert [q["id"] for q in questions] != list(ASK.values())
    failures = sum(test_registration(a, entries[i-1]["certificate"]) for i,a in enumerate(entries))
    isolated_inputs(entries)
    for q in questions:
        visible = q["objective"] + " " + q.get("note","")
        assert all(identifier not in visible for identifier in ids)
        if q["answer"] is not None:
            assert not re.search(r"(?<!\d)" + re.escape(q["answer"]) + r"(?!\d)", visible)
    positions = []
    for domain in DOMAINS.values():
        relevant = [r for r in runs if r["domain"] == domain]
        assert len(relevant) == 5 and sum(r["share"] for r in relevant) == 4
        positions.append([r["share"] for r in relevant].index(False))
    assert len(set(positions)) == len(positions)
    tables, names, facts, gates = {}, {}, {}, {}
    seen_corrections, seen_withdrawals, seen_initial_failures = set(), set(), set()
    for run in runs:
        assert set(run) == {"id","domain","objective","share","attempts"}
        assert type(run["share"]) is bool and 0 < len(run["objective"]) <= 350
        assert len(run["attempts"]) == 5
        run_keys = set()
        for item in run["attempts"]:
            entry = item["id"]
            key, target, probe, predicted, before, after = oracle._INPUTS[entry]
            pair = key,target
            run_keys.add(key)
            assert pair not in names and run["domain"] == DOMAINS[key[0]]
            assert run["share"] == (key not in PRIVATE)
            assert set(item) == ({"id","check","certificate"} | ({"updated"} if after else set()))
            names[pair] = entry
            value = inspect_check(item["check"],entry,before,key,target,probe,predicted)
            if item["check"]["status"] == "unresolved":
                seen_initial_failures.add(pair)
            if after is not None:
                assert run["share"] and before != after
                assert item["check"]["status"] in {"partial","conditional"}
                value2 = inspect_check(item["updated"],entry,after,key,target,probe,predicted)
                if item["updated"]["status"] == "unresolved":
                    seen_withdrawals.add(pair)
                else:
                    assert value != value2
                    seen_corrections.add(pair)
                value = value2
            current = after if after is not None else before
            # Independent target rows for the same profile must agree on the final table.
            assert tables.setdefault(key,current) == current
            if run["share"]:
                facts[pair] = value
                gates[pair] = (probe,predicted,isinstance(value,tuple))
        assert len(run_keys) == 1
    assert len(tables) == len(set(tables.values())) == 20
    assert len(facts) == 80
    assert seen_corrections == CORRECTED and seen_withdrawals == WITHDRAWN
    assert seen_initial_failures == INITIAL_FAILURE
    return tables, names, facts, gates, failures


def question_checks(questions, names, facts):
    view = solve_view(facts)
    reverse = {value:key for key,value in ASK.items()}
    result = {}
    for q in questions:
        code = reverse[q["id"]]
        assert set(q) in ({"id","domain","objective","targets","answer","justification"},
                          {"id","domain","objective","note","targets","answer","justification"})
        assert q["domain"] == DOMAINS[code[0]]
        assert 0 < len(q["objective"]) + len(q.get("note","")) <= 350
        assert 0 < len(q["justification"]) <= 350
        assert isinstance(q["targets"],list)
        assert len(q["targets"]) == len(set(q["targets"])) <= 3
        if code in view:
            answer, keys = view[code]
            assert str(answer) == q["answer"], (code,answer,q["answer"])
            assert {names[key] for key in keys} == set(q["targets"]), code
            assert keys <= facts.keys()
        else:
            assert q["answer"] is None and q["targets"] == []
        result[code] = q
    for field in DOMAINS:
        rows = {c:q for c,q in result.items() if c[0] == field}
        assert len(rows) == 16
        assert Counter(len(q["targets"]) for q in rows.values()) == {0:4,1:4,2:4,3:4}
        assert all((c in view) == (int(c[1:]) <= 12) for c in rows)
        paired = defaultdict(list)
        for q in rows.values():
            paired[q["objective"]].append(q)
        pairs = [items for items in paired.values() if len(items) == 2]
        assert len(pairs) >= 2
        for a,b in pairs:
            assert a["note"] and b["note"] and a["note"] != b["note"]
            assert a["answer"] != b["answer"] and set(a["targets"]) != set(b["targets"])
        supports = [view[c][1] for c in rows if c in view]
        assert any(s & CORRECTED for s in supports)
        assert sum(any(k in CONDITIONAL for k,_ in s) for s in supports) >= 2
        assert not any(s & WITHDRAWN for s in supports)
    return view


def full_truth(tables, gates, field=None):
    """Direct, complete-data evaluation for counterexamples, never as public evidence."""
    answers = {}

    def mean(values):
        data = list(values)
        return F(sum(data),len(data))

    def save(code, value):
        assert code not in answers
        answers[code] = F(value)

    if field in (None,"m"):
        periods = {k:labels(data) for k,data in tables.items() if k[0] == "m"}
        def home(key, n):
            return {i for i,p in enumerate(periods[key]) if n % p == 0}

        save("m01", len(home("mw",-6)))
        save("m02", len(home("mf",-6)))
        save("m03", abs(len(home("mw",10)) - gates["mw",9][1]))
        save("m04", sum(1 for _ in combinations(home("mo",10),2)))
        save("m05", dict(tables["mk"])[4])
        save("m06", dict(tables["mf"])[9])
        save("m07", mean(i in home("mw",3) for i in home("mw",6)))
        save("m08", sum(1 for _ in product(home("mf",2),home("mo",5))))
        save("m09", len(home("mw",2) | home("mw",3)))
        save("m10", len(home("mf",2) | home("mf",3)))
        save("m11", mean(periods["mk"][i] == 8 for i in home("mk",16)))
        save("m12", sum(i != j for i,j in product(home("mf",6),home("mf",9))))
        save("m13", len(home("ml",4)))
        save("m14", len(home("mk",12)))
        save("m15", periods["mo"].count(10))
        save("m16", periods["mw"].count(9))

    if field in (None,"p"):
        states = {k:guests(data) for k,data in tables.items() if k[0] == "p"}
        save("p01", sum(i != j for i,j in product(range(len(states["pa"])),repeat=2)))
        save("p02", sum(2 for _ in states["pg"]))
        save("p03", sum(1 for n in states["ph"] for _ in range(n)))
        save("p04", sum((n+1) % 2 for n in states["pc"]))
        for name, a, b in [("pc","p05","p09"),("pg","p06","p10")]:
            mu = mean(states[name])
            save(a,mu)
            # Exact sum of squared deviations, aggregated by level for speed.
            save(b,F(sum(freq*(n-mu)**2 for n,freq in Counter(states[name]).items()),
                     len(states[name])))
        save("p07", mean(n for n in states["pa"] if n % 2 == 0))
        save("p08", sum(1 for n in states["ph"] for _ in combinations(range(n),2)))
        save("p11", sum((n+1)**2 for n in states["ph"] for _ in range(2)))
        save("p12", mean(n if n%2 else 0 for n in states["pa"]))
        save("p13", len(states["pf"]))
        save("p14", mean(n % 2 == 0 for n in states["ph"]))
        save("p15", mean(n if n%2 == 0 else 0 for n in states["pc"]))
        save("p16", mean(n == 2 for n in states["pa"]))

    if field in (None,"e"):
        logs = {k:timeline(data) for k,data in tables.items() if k[0] == "e"}
        save("e01", sum(F(5,8) for _ in reversed(logs["er"][3])))
        save("e02", sum(3*waiting for waiting in logs["el"][2]))
        save("e03", sum(wait == 0 for wait in logs["ec"][0]))
        save("e04", F(logs["el"][1][0],gates["el","I"][1]))
        for key, a, b in [("er","e05","e09"), ("et","e06","e10")]:
            wait, service, waiting, busy = logs[key]
            save(a,mean(not active for active in busy))
            save(b,mean(w+s for w,s in zip(wait,service)))
        save("e07", mean(logs["el"][0]))
        save("e08", mean(logs["ec"][1]))
        save("e11", mean(w for w in logs["et"][0] if w))
        save("e12", mean(q+s for q,s in zip(logs["el"][2],logs["el"][3])))
        save("e13", sum(logs["ep"][3]))
        save("e14", sum(logs["ec"][2]))
        save("e15", mean(w for w in logs["el"][0] if w))
        save("e16", max(logs["et"][2]))

    if field in (None,"v"):
        versions = {k:readings(data) for k,data in tables.items() if k[0] == "v"}
        def pairs(key,minimum,total):
            return sum(a+b == total and min(a,b) >= minimum
                       for a,b in product(versions[key],repeat=2))

        save("v01", sum(2*n + 1 == 17 for n in versions["vl"]))
        save("v02", sum(2*n + 3 == 21 for n in versions["vb"]))
        save("v03", sum(i == j == 7 for i,j in combinations(versions["vs"],2)))
        save("v04", sum(1 for n in versions["vd"] if n == 8 for _ in range(n)))
        save("v05", pairs("vs",6,13))
        save("v06", pairs("vl",6,13))
        save("v07", sum(i == 7 and j == 11 for i,j in product(versions["vb"],versions["vd"])))
        save("v08", mean(n == 9 for n in versions["vb"] if n in (8,9)))
        save("v09", pairs("vs",7,16))
        save("v10", pairs("vl",7,16))
        save("v11", mean(n for n in versions["vd"] if n in (8,9,11)))
        endings = [("vs",n+2) for n in versions["vs"]] + [("vd",n) for n in versions["vd"]]
        save("v12", sum(i == 9 and j == 12 for i,(_,j) in product(versions["vb"],endings)))
        save("v13", versions["vn"].count(9))
        save("v14", pairs("vd",8,18))
        save("v15", mean(n == 11 for n in versions["vb"] if n in (10,11)))
        save("v16", pairs("vs",10,21))
    assert set(answers) == {c for c in ASK if field is None or c[0] == field}
    return answers


def change_cycles(data, edits):
    changed = dict(data)
    for n,difference in edits.items():
        changed[n] = changed.get(n,0) + difference
    assert min(changed.values()) >= 0
    return tuple(sorted(changed.items()))


def vary_fixed(data, exponents, selected):
    """Invert the divisor relations to move a single fixed-set size."""
    for scale in range(1,121):
        for step in (scale, -scale):
            shifts = {}
            for n in sorted(exponents):
                change = step if n == selected else 0
                rest = change - sum(d*dc for d,dc in shifts.items() if n % d == 0)
                if rest % n or dict(data).get(n,0) + rest//n < 0:
                    break
                shifts[n] = rest//n
            else:
                return change_cycles(data, shifts)
    raise AssertionError((exponents,selected))


def adjust_guests(data, edits):
    q, g = data
    changed = tuple(n + (edits[i] if i < len(edits) else 0) for i,n in enumerate(g))
    assert all(n >= 0 for n in changed)
    return q,changed


def retime(jobs, delays=None, service=None):
    delays, service = delays or {}, service or {}
    return tuple((r+delays.get(i,0),s+service.get(i,0)) for i,(r,s) in enumerate(jobs))


def spell(data, length, step):
    floor, routes = data
    alternate = list(routes[-1][0])
    alternate[length-floor] += step
    assert min(alternate) >= 0
    return floor, routes[:-1] + ((tuple(alternate),),)


def substitute_lead(data):
    floor, routes = data
    cell = routes[0][0]
    lead = ((cell[0]+1,) + cell[1:],) + routes[0][1:]
    return floor,(lead,) + routes[1:]


def alternatives(tables):
    # Include the visible adjoining controls for the failed permutation trials.
    for key, exponents in [("mw",(1,2,3,6,10)),("mf",(1,2,3,6,9)),
                           ("mk",(2,4,8,13,16)),("mo",(4,5,6,8,10))]:
        for n in exponents:
            if key == "mk" and n == 13:
                continue  # keep the recheck's failed control unchanged
            yield key,vary_fixed(tables[key],exponents,n)
    for key, n in [("ml",4),("mk",12),("mw",9)]:
        yield key,change_cycles(tables[key],{n:1})
    yield "mo",change_cycles(tables["mo"],{1:-10,2:5,5:2,10:-1})

    # Integer directions for Z, M, Q, E, K respectively. Each changes one moment.
    directions = {
        1: [(3,12,-6,-4,3),(-1,-1,2,1,-1),(1,0,-2,0,1),
            (5,-12,6,4,-3),(-1,2,0,-2,1)],
        2: [(48,96,-24,-8,3),(-16,-8,8,2,-1),(16,0,-8,0,1),
            (80,-96,24,8,-3),(-16,16,0,-4,1)],
    }
    for key in ("pc","pg","pa","ph"):
        data = tables[key]
        for d in directions[data[0]]:
            yield key,adjust_guests(data,d)
    yield "pf",adjust_guests(tables["pf"],(1,))
    yield "pa",adjust_guests(tables["pa"],(-1,1,2,-2,-1,1))

    # Preserve the other public measurements while changing one clock statistic.
    for key, gap in [("er",8),("et",10),("el",11),("ec",9)]:
        jobs = tables[key]
        yield key,retime(jobs,{i:1 for i in range(gap,len(jobs))})
        yield key,retime(jobs,{i:-1 for i in range(gap,len(jobs))},{len(jobs)-1:1})
        yield key,retime(jobs,{2:-1})
        idx = 6 if key == "ec" else len(jobs)-1
        r,s = jobs[idx]
        d = timeline(jobs)[0][idx]
        assert s >= 2 and d >= 2
        split = ((r+1,1),(r+d,s-1))
        yield key,jobs[:idx] + split + jobs[idx+1:]
    yield "et",retime(tables["et"],{1:1,2:-1})
    yield "el",retime(tables["el"],{1:-1,2:1})
    yield "ec",retime(tables["ec"],{1:1,3:-1})
    yield "el",retime(tables["el"],{1:-2},{0:-2,1:2})
    yield "ep",retime(tables["ep"],service={len(tables["ep"])-1:1})
    yield "et",retime(tables["et"],{2:1,3:1,4:-5,11:3})

    # An extra independent whole reading can change a duration class alone.
    for key in ("vs","vl","vn","vd","vb"):
        floor = tables[key][0]
        for t in range(floor,floor+6):
            yield key,spell(tables[key],t,1)


def before_revision(key, current):
    """Reverse the registered edit on a compatible alternative table."""
    if key == "mo":
        return change_cycles(current,{10:-2,20:1})
    if key == "mk":
        return change_cycles(current,{6:-1,7:-1,13:1})
    if key == "pa":
        return adjust_guests(current,(-4,))
    if key == "ph":
        return adjust_guests(current,(0,)*8+(2,))
    if key == "el":
        return retime(current,{8:1})
    if key == "ec":
        return retime(current,service={0:1})
    if key == "vb":
        return spell(current,9,-3)
    if key == "vd":
        return substitute_lead(current)
    raise AssertionError(key)


def public(tables, gates):
    """Compare all current numerical content, including visible diagnostics.

    The view omits forecasts on successful checks. In an alternative they
    can match its audit. A recheck must keep that same forecast throughout.
    The profile, objective, assumptions, wording and statuses remain fixed.
    """
    observed = {key:summarize(key,t) for key,t in tables.items()}
    result = {}
    for pair, (spot,forecast,failed) in gates.items():
        key, target = pair
        values, probes = observed[key]
        control = probes[spot]
        if failed:
            assert control != forecast, (pair,control,forecast)
            result[pair] = (control,forecast)
        else:
            forecast = control
            result[pair] = values[target]
        if pair in CORRECTED | WITHDRAWN:
            old = before_revision(key,tables[key])
            old_values, old_probes = summarize(key,old)
            assert old_probes[spot] == forecast
            if pair in CORRECTED:
                assert old_values[target] != values[target]
    return result


def challenge(tables, facts, gates, solved):
    assert public(tables,gates) == facts
    baseline = full_truth(tables,gates)
    for code,(num,_) in solved.items():
        assert baseline[code] == num
    for key,target,spot,predicted,before,after in oracle._INPUTS.values():
        if after is not None:
            assert before_revision(key,after) == before
    needed = defaultdict(set)
    ambiguous = set()
    tested = set()
    for key, altered in alternatives(tables):
        assert altered != tables[key] and (key,altered) not in tested
        tested.add((key,altered))
        alt = dict(tables)
        alt[key] = altered
        measurements = public(alt,gates)
        changed = {k for k,x in facts.items() if measurements[k] != x}
        assert len(changed) <= 1, (key,changed)
        new = baseline.copy()
        new.update(full_truth(alt,gates,key[0]))
        for code,(value, used) in solve_view(measurements).items():
            assert value == new[code] and used == solved[code][1], code
        for code in ASK:
            if new[code] == baseline[code]:
                continue
            if not changed:
                assert code not in solved, code
                ambiguous.add(code)
            elif code in solved:
                assert changed <= solved[code][1], (code,changed)
                needed[code].update(changed)
    for code,(_, keys) in solved.items():
        assert needed[code] == keys, (code,needed[code],keys)
    assert ambiguous == set(ASK) - solved.keys(), set(ASK) - solved.keys() - ambiguous
    return len(tested),sum(map(len,needed.values())),len(ambiguous)


def reject_bad_keys(questions, names, facts):
    """Each saved number and each target set must be independently enforced."""
    rejected = 0
    for index, q in enumerate(questions):
        corrupt = [dict(q,answer="0" if q["answer"] != "0" else "1"),
                   dict(q,targets=[] if q["targets"] else [next(iter(names.values()))])]
        for replacement in corrupt:
            changed = questions.copy()
            changed[index] = replacement
            try:
                question_checks(changed,names,facts)
            except AssertionError:
                rejected += 1
            else:
                raise AssertionError("A corrupt scoring field passed")
    assert rejected == 128
    return rejected


def main():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    data = json.loads((HERE / "catalogue.json").read_text(encoding="utf-8"))
    tables,names,facts,gates,invalid = catalogue_checks(data)
    solved = question_checks(data["questions"],names,facts)
    worlds,dependencies,gaps = challenge(tables,facts,gates,solved)
    rejected = reject_bad_keys(data["questions"],names,facts)
    print("PASS   4 fields   20 runs   100 attempts   108 checks   64 questions")
    print(f"PASS   {invalid} invalid calls rejected   {len(solved)} public derivations")
    print(f"PASS   108 checks in isolation   {rejected} altered scoring fields rejected")
    print(f"PASS   {worlds} alternatives   {dependencies} necessary references   {gaps} unsupported")
    print(f"CPU seconds {time.process_time() - CLOCK:.3f}")


if __name__ == "__main__":
    main()
