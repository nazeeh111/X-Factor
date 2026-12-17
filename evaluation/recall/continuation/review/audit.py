"""Independent, read-only audit of the frozen author and reader packets.

Run with python3 -IBS audit.py. All nonstandard executable input is pinned.
Question ordinals below follow the frozen blind q.json, not the author's order.
"""
import ast
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import importlib.util
from itertools import combinations
import json
from math import prod
from pathlib import Path
import random
import re
import sys
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
AUTHOR = HERE.parent / "cases"
COMMITS = HERE.parent
HASH = {
    AUTHOR / "SHA256SUMS": "092365cc796f2a4b2ce097443d5af5f27c20463f7841c3468cab96342524a4f8",
    COMMITS / "commitment.sha256": "3ed3a9fc4e1cb707dd77f4f43c942ad4a642c6da78849d49f7d100c054ae3cb5",
    COMMITS / "reader.sha256": "d8fcb7d31880bf613886a3702bc776aca29b33de2a7c0f425395c2c8a20d0db6",
    HERE / "predictions.json": "6f127b4934c361d52370904075368014ed850b08c817e1d33e89683640109ba8",
    HERE / "q.json": "4be986a4ccf67935d3ad496769d67068c190bb0dee67961caad38140a62dffae",
    HERE / "evidence.json": "1505f6fb13516d99a41ef5050fb5c10241eef50deadbbd62662685f4d3b18d87",
    HERE / "instructions.md": "8c37086f42b09855d2420b60d404dd2af071357a47ea5a0b28095263e8a94b8b",
    HERE / "audit.md": "7ec9d889800e1c70e97d7aef28c653007e65cd6fd466c34ca732f50cf1d0a4f1",
    HERE / "notes.md": "9234208d42f066a8cec4ced024a71531147e2f248c3212a0b2fc3a371b2d13ed",
}


def pin():
    for file, expected in HASH.items():
        assert hashlib.sha256(file.read_bytes()).hexdigest() == expected, file
    for name, path, label in [
        ("commitment.sha256", AUTHOR / "SHA256SUMS", "cases/SHA256SUMS"),
        ("reader.sha256", HERE / "predictions.json", "review/predictions.json"),
    ]:
        assert (COMMITS / name).read_text().split() == [HASH[path], label]
    checks = [row.split() for row in (AUTHOR / "SHA256SUMS").read_text().splitlines()]
    assert [k for _, k in checks] == ["README.md", "catalogue.json", "controls.py", "oracle.py"]
    for h, k in checks:
        assert hashlib.sha256((AUTHOR / k).read_bytes()).hexdigest() == h


def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)


def read(file):
    return json.loads(file.read_text(encoding="utf8"), object_pairs_hook=unique)


def literal(file, var):
    """Extract only literal inputs, rejecting duplicate keys before evaluating."""
    tree = ast.parse(file.read_text(encoding="utf8"))
    node, = [s.value for s in tree.body if isinstance(s, ast.Assign)
             and isinstance(s.targets[0], ast.Name) and s.targets[0].id == var]
    assert isinstance(node, ast.Dict)
    data = ast.literal_eval(node)
    assert len(data) == len(node.keys)
    return data


def equal(left, right):
    assert json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True), (left, right)


# Each independent solver returns the exact canonical witness, numerical facts
# and any extra trial condition. Neither the submitted witness nor the supplied
# solvers are consulted when generating these results.
def composition(d):
    n, k, digit, mode = d
    assert k % 2 == 0 and digit in ("", "1", "2", "3")

    def walk(size, weight, mirrored):
        # Count paths by (total, last digit), retaining the least word per state.
        states = {(0, ""): (1, "")}
        for _ in range(size):
            nxt = {}
            for (total, last), (ways, word) in states.items():
                for part in "123":
                    if part == last == digit:
                        continue
                    key = (total + int(part), part)
                    count, least = nxt.get(key, (0, word + part))
                    nxt[key] = (count + ways, min(least, word + part))
            states = nxt
        good = [p for (t, last), p in states.items()
                if t == weight and not (mirrored and last == digit)]
        return sum(c for c, _ in good), min((w for _, w in good), default="")

    full, first = walk(k, n, False)
    fixed, half = walk(k // 2, n // 2, True) if n % 2 == 0 else (0, "")
    assert (full - fixed) % 2 == 0 and first <= first[::-1]
    count = {"ordered": full, "fixed": fixed, "classes": (full + fixed) // 2}[mode]
    assert count
    return (half + half[::-1] if mode == "fixed" else first,
            dict(n=n, k=k, ban=digit, count=count),
            dict(forbidden_join=digit * 2) if digit else {})


def light(d):
    amps, angles, gain, plate = d
    assert len(amps) == len(angles) == 4 and plate in range(5)
    assert all(a > 0 for a in amps) and all(q in range(4) for q in angles)
    signed = [-v if i == plate else v for i, v in enumerate(amps, 1)]
    bins = [sum(v for v, q in zip(signed, angles) if q == r) for r in range(4)]
    x, y = bins[0] - bins[2], bins[1] - bins[3]
    # Power from the pairwise interference terms, independently of x and y.
    norm = sum(a ** 2 for a in amps)
    for i, j in combinations(range(4), 2):
        delta = (angles[i] - angles[j]) % 4
        norm += 2 * signed[i] * signed[j] * (1, 0, -1, 0)[delta]
    assert norm == x * x + y * y
    return (f"{x},{y}", dict(x=x, y=y, power=gain * norm, gain=gain, arm=plate),
            dict(half_wave_plate_in_path=plate) if plate else {})


def cut(d):
    stock, sizes, sep, rates, quotas, cap = d
    # Each piece costs one separator extra. Credit back one separator overall.
    # A state keeps the best score and lexicographic layout for fixed usage.
    states = {(0, 0): (0, (0, 0, 0))}
    for i, quota in enumerate(quotas):
        for _ in range(quota):
            nxt = states.copy()
            for (used, n), (score, counts) in states.items():
                new = used + sizes[i] + sep
                if new > stock + sep or (cap and n >= cap):
                    continue
                p = list(counts)
                p[i] += 1
                key = new, n + 1
                nxt[key] = max(nxt.get(key, (-1, ())), (score + rates[i], tuple(p)))
            states = nxt
    points, area, plan = max((score, used, p) for (used, n), (score, p) in states.items() if n)
    answer = "/".join(map(str, plan))
    return (answer, dict(plan=answer, points=points, length=stock, tail=stock+sep-area,
                         cap=cap, trim=sep, parts=sum(plan)), dict(piece_limit=cap) if cap else {})


def chant(d):
    a, b, gap, sub, omit = d
    if omit:
        b = b[:-1]
    # Enumerate every complete sequence of operations, without merging prefixes.
    costs = Counter()
    stack = [(0, 0, 0)]
    while stack:
        i, j, cost = stack.pop()
        if i == len(a) or j == len(b):
            costs[cost + gap * (len(a) + len(b) - i - j)] += 1
            continue
        stack.extend(((i+1, j, cost+gap), (i, j+1, cost+gap),
                      (i+1, j+1, cost + (a[i] != b[j]) * sub)))
    least = min(costs)
    return (least, dict(cost=least, ways=costs[least], sub=sub, gap=gap, signs=len(b)),
            dict(copy_ending="leave out the faint final sign") if omit else {})


def routes(d):
    batch, extra = d
    cards = [s for s, n in batch for _ in range(n)] + ([extra] if extra else [])
    assert all(sorted(s) == list("ABCJ") for s in cards)
    choices = [""]
    for letter in "ABCJ":
        choices = [s[:i] + letter + s[i:] for s in choices for i in range(len(s)+1)]
    assert len(set(choices)) == 24
    losses = {}
    for route in choices:
        # Bubble each card into the proposed order by adjacent transpositions.
        loss = 0
        for card in cards:
            rest = list(card)
            for letter in route:
                swaps = rest.index(letter)
                loss += swaps
                rest.pop(swaps)
        losses[route] = loss
    return losses, len(cards)


def tour(d):
    losses, voters = routes(d)
    least = min(losses.values())
    opt = sorted(r for r in losses if losses[r] == least)
    return (opt[0], dict(route=opt[0], loss=least, ties=len(opt), voters=voters),
            dict(include_late_card=d[1]) if d[1] else {})


SOLVE = {"composition": composition, "light": light, "cut": cut, "chant": chant, "tour": tour}
FIELDS = {"combinatorics": "composition", "optics": "light", "engineering": "cut",
          "musicology": "chant", "socialchoice": "tour"}
PRIMARY = {"composition": "count", "light": "power", "cut": "points", "chant": "cost", "tour": "loss"}

# These are the exact rejections named in the frozen blind answers. Check each
# diagnostic independently before comparing it with any program output.
DIAG = {
    5: "m8ux2jrp0zdr", 6: "yd322lh9vkjx", 17: "quwdirc0i1b4", 54: "bgt4uotqpndt",
    68: "ujcjo3iyw0yo", 98: "hz7e21d5rifw", 100: "dmo6876tkk8o", 102: "yxmp641ejqk2",
    109: "xp13tfmxqm2r", 111: "f990pzderpmb",
}
CHANGES = {
    "xp13tfmxqm2r": 2, "utkga5qi6pmk": 2, "yxmp641ejqk2": 1, "ytk3un6mx70o": 2,
    "hz7e21d5rifw": 2, "hgqwovhpr7mg": 3, "dmo6876tkk8o": 1, "r8rzdul3w4wr": 3,
    "yd322lh9vkjx": 0, "xzwkf2zxxvht": 0,
}


def rejection(i, proposed, old, d, witness, v, text):
    assert i in DIAG.values()
    if i == DIAG[17]:
        assert len(proposed) == d[1] and sum(map(int, proposed)) == 15 != d[0]
        assert "do not sum" in text
    elif i == DIAG[109]:
        assert old[2] == "" and d[2] == "1" and "11" in proposed and "forbidden join 11" in text
    elif i == DIAG[54]:
        assert proposed == f"{sum(d[0])},0" and witness == "1,3" and "phase offsets" in text
    elif i == DIAG[102]:
        assert d[3] == 3 and [j for j in range(4) if old[1][j] != d[1][j]] == [1]
        assert "corrected on path 2" in text and "withdrawn" in text and witness != proposed
    elif i in (DIAG[5], DIAG[98]):
        p = tuple(map(int, proposed.split("/")))
        bare = sum(a*b for a, b in zip(d[1], p))
        assert bare <= d[0] and bare + d[2] * (sum(p)-1) - d[0] == 2
        assert f"Allowing {d[2]} cm" in text and "2 cm over" in text
    elif i == DIAG[68]:
        assert len(d[0]) == len(d[1]) and not d[4]
        assert proposed == d[3] * sum(x != y for x, y in zip(*d[:2])) > witness
        assert "strictly by position" in text
    elif i == DIAG[100]:
        assert d[4] and [j for j, pair in enumerate(zip(old[1], d[1])) if pair[0] != pair[1]] == [2]
        assert witness != proposed and "sign 3" in text
    elif i in (DIAG[6], DIAG[111]):
        diff = routes(d)[0][proposed] - v["loss"]
        if i == DIAG[6]:
            assert diff == 8 and d[1] == "JBCA" and "8 avoidable" in text
        else:
            votes = {r[0]: n for r, n in d[0]}
            assert sorted(votes, key=lambda k: -votes[k]) == list(proposed)
            assert diff == 6 and "6 extra" in text
    else:
        raise AssertionError(i)


def check_context(field, label, d, i, changed):
    name = label.lower()
    if field == "cut":
        material, = [s for s in ("cotton", "linen", "hemp") if s in name]
        order, = [s for s in ("matinee", "evening", "tour") if s in name]
        sizes, trim = {"cotton": ((32,21,13),1), "linen": ((34,23,12),2),
                       "hemp": ((34,22,14),2)}[material]
        fees, quota = {"matinee": ((22,13,9),(3,4,6)), "evening": ((18,17,8),(3,5,4)),
                       "tour": ((15,15,11),(2,4,5))}[order]
        if i == DIAG[98] and not changed:
            trim = 1
        if i == "hgqwovhpr7mg" and changed:
            fees = (15,16,12)
        assert d[:5] == (96 if "short" in name else 132, sizes, trim, fees, quota)
        assert bool(d[5]) == ("with handling limit" in name)
    elif field == "chant":
        assert set(d[0]+d[1]) <= set("UDH")
        assert d[4] == ("shortened" in name or "without the faint" in name)
        higher = i == "scw5ldrdhsnd" or (changed and i == "r8rzdul3w4wr")
        assert d[2:4] == (1, 3 if higher else 2)
    elif field == "light":
        color, = [s for s in ("green", "red", "violet") if s in name.split()]
        expected = {("green",True):2, ("red",True):4, ("violet",True):2,
                    ("green",False):1, ("red",False):3}[color, "fan" in name]
        if i == "ytk3un6mx70o" and not changed:
            expected = 2
        assert d[2] == expected
    elif field == "tour":
        assert bool(d[1]) == ("addendum" in name or "late card" in name)
        assert all(m > 0 and type(m) is int for _, m in d[0])


def check_versions(runs, cases):
    # Finish calculating the entire table before importing the audited oracle.
    data, expected, current = {}, {}, {}
    shared, subjects, all_inputs = set(), {}, set()
    present, withdrawn = defaultdict(set), defaultdict(set)
    edits, invalid, conditional = set(), set(), set()
    for r in runs:
        for a in r["attempts"]:
            i = a["id"]
            assert i not in data
            data[i] = a
            subjects[i] = r["domain"]
            if r["share"]:
                shared.add(i)
            field, label, old, new, reports = cases[i]
            assert FIELDS[r["domain"]] == field
            assert (new is not None) == ("updated" in a)
            if new is not None:
                assert len(new) == len(old) and i in shared
                assert [j for j in range(len(new)) if new[j] != old[j]] == [CHANGES[i]]
                assert a["check"]["status"] != "unresolved"
                edits.add(i)
            current[i] = a.get("updated", a["check"])
            versions = [old] + ([new] if new is not None else [])
            assert len(reports) == len(versions)
            for rev, d in enumerate(versions):
                check_context(field, label, d, i, rev)
                assert (field, d) not in all_inputs
                all_inputs.add((field, d))
                result = SOLVE[field](d)
                expected[i, rev] = result
                witness, v, scope = result
                cert = a["certificate"]
                check = a["updated" if rev else "check"]
                if type(cert) is type(witness) and cert == witness:
                    claim, detail = reports[rev]
                    assert "{"+PRIMARY[field]+"}" in claim
                    answer = dict(status="conditional" if scope else "partial",
                                  verified_claim=claim.format(**v), detail=detail.format(**v))
                    if scope:
                        answer["assumptions"] = scope
                    equal(check, answer)
                    if check is current[i]:
                        present[field].add(v[PRIMARY[field]])
                        if scope:
                            conditional.add(i)
                    elif current[i]["status"] == "unresolved":
                        withdrawn[field].add(v[PRIMARY[field]])
                else:
                    assert check["status"] == "unresolved" and set(check) == {"status", "detail"}
                    assert check is current[i] and i in shared
                    rejection(i, cert, old, d, witness, v, check["detail"])
                    invalid.add(i)
    assert set(cases) == set(data) and len(all_inputs) == len(expected) == 121
    assert edits == set(CHANGES) and invalid == set(DIAG.values())
    for field in SOLVE:
        ids = {i for i in data if cases[i][0] == field}
        assert len(edits & ids) == len(invalid & ids) == 2
        assert len(invalid & edits & ids) == len(withdrawn[field]) == 1
        assert present[field].isdisjoint(withdrawn[field])
    assert len(conditional) == 35
    assert Counter(a["status"] for a in current.values()) == dict(partial=66, conditional=35, unresolved=10)
    assert len(shared) == 96 and len(data) == 111
    print("Verified 121 inputs, 111 proposals, 10 revisions and 10 current rejections.")
    print("Current results by input version for all 10 changes (computed witnesses only):")
    for i in sorted(edits):
        before, after = expected[i,0], expected[i,1]
        print(i, current[i]["status"], before[:2], "=>", after[:2])
    return data, expected, current, shared, subjects


def challenge_oracle(cases, data, expected):
    spec = importlib.util.spec_from_file_location("reviewed_author_oracle", AUTHOR / "oracle.py")
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    assert oracle.CASES == cases
    rejected = 0
    for (i, rev), (witness, v, scope) in expected.items():
        field, label, original, replacement, _ = cases[i]
        d = replacement if rev else original
        equal(oracle._SOLVE[field](d), (witness, v, scope))
        cert = data[i]["certificate"]
        check = data[i]["updated" if rev else "check"]
        equal(oracle.verdict(i, cert, bool(rev)), check)
        good = oracle.verdict(i, witness, bool(rev))
        assert good["status"] == ("conditional" if scope else "partial")
        equal(good.get("assumptions", {}), scope)
        # Probe near misses, including valid noncanonical witnesses.
        bad = [True, False, None, {}, [], {"candidate":witness}, str(witness)+"\n",
               "\u200b"+str(witness), "\u00a0"+str(witness), [witness]]
        if field == "tour":
            bad += [r for r in routes(d)[0] if r != witness]
        elif field == "light":
            bad += [f"{v['y']},{v['x']}", f"{-v['x']},{-v['y']}", str(v["power"])]
        elif field == "composition":
            bad += [witness[::-1], int(witness), str(v["count"])]
        elif field == "chant":
            bad += [float(witness), str(witness), -1, witness+2, v["ways"]]
        else:
            bad += [witness[::-1], "0/0/0", witness.replace("/", "-"), str(v["points"])]
        seen = set()
        for b in bad:
            key = json.dumps(b)
            if key in seen or key == json.dumps(witness):
                continue
            seen.add(key)
            result = oracle.verdict(i, b, bool(rev))
            assert result["status"] == "unresolved" and set(result) == {"status", "detail"}
            rejected += 1
        good.get("assumptions", {}).clear()
        good["detail"] = "mutation"
        equal(oracle.verdict(i, cert, bool(rev)), check)
        if replacement is None:
            equal(oracle.verdict(i,cert,True), check)
    for i in reversed(list(data)):
        equal(oracle.verdict(i,data[i]["certificate"]), data[i]["check"])
    for unknown in [None, False, [], {}, "nonexistent"]:
        assert oracle.verdict(unknown, "1")["status"] == "unresolved"
    print("Independent certificate rejection checks:", rejected, "plus 5 unregistered IDs.")
    # Out-of-contract truthy non-booleans can select a replacement. No such
    # selector occurs in the catalogue or in the valid replay above.
    selected = sum(oracle.verdict(i, data[i]["certificate"], "false") == data[i]["updated"]
                   for i in CHANGES)
    print("String 'false' selects the updated check in", selected, "of 10 revisions.")

# Manually transcribed from the sealed, pre-disclosure answers. The operands
# follow the reader's order, so a swapped source is observable even where the
# target SET matches. Record claim variables as well as extra conditions.
FACTS = {
    1: ("points", 70, 60), 2: ("count", 1107, 19), 8: ("power", 164),
    10: ("tail", 1, 1, 3), 11: ("power", 290), 13: ("route", "JCAB", "JCAB"),
    14: ("cost", 1, 2, 1), 15: ("points", 62, 62), 16: ("power", 260, 4),
    18: ("route", "JABC"), 21: ("points", 100, 84, 93), 24: ("route", "CBJA"),
    25: ("route", "CBJA", "CJAB", "BJAC"), 26: ("x y", 5, -11),
    27: ("power", 584, 290), 28: ("count", 30), 30: ("route ties loss", "BCJA", 4, 38),
    31: ("loss", 29, 33), 32: ("ties", 1, 1, 4), 35: ("count", 2850, 30, 1280),
    36: ("power", 519, 519), 38: ("count", 784, 16), 39: ("points", 100),
    41: ("points", 84, 80), 42: ("power", 54, 15, 519), 43: ("cost ways", 1, 1, 0, 1),
    44: ("count", 16, 19, 16), 45: ("power", 173, 200, 0), 46: ("plan", "2/0/2"),
    49: ("ties", 1, 6), 50: ("x y power", 5, -11, 584, 11, 5, 584),
    51: ("points", 60, 60), 52: ("loss", 29, 38, 14), 53: ("count", 784, 16, 328),
    55: ("count", 200), 56: ("count", 677, 1280), 58: ("power", 260, 226, 4),
    59: ("loss", 39, 41), 60: ("count", 151), 61: ("count", 19), 62: ("cost", 2),
    63: ("route", "CBJA", "CBJA"), 64: ("cost", 3, 2), 65: ("ways", 2, 2, 4),
    66: ("cost", 2, 1), 67: ("points", 70, 70, 89), 69: ("cost", 0),
    71: ("points", 58, 57), 76: ("count", 784, 784), 77: ("tail", 9),
    78: ("count", 5, 151), 79: ("power", 173, 200), 82: ("route voters", "JACB", 17),
    83: ("ways sub", 5, 3), 85: ("ways", 2, 2), 86: ("loss voters", 30,14,24,11,29,17),
    87: ("points", 87), 88: ("count", 577), 89: ("count", 577, 11), 91: ("ways", 7,17,2),
    92: ("power", 519), 93: ("tail", 3,9), 94: ("cost sub", 2,3,3,3),
    96: ("points", 80,85,89), 99: ("ways",6), 103: ("cost ways",3,4,2,4),
    104: ("loss voters",38,16,36,15), 105: ("cost sub",2,2,2,3,5,2),
    106: ("power",226), 107: ("route","JCAB"), 108: ("power",244,164,8),
    110: ("power gain",519,3), 113: ("power",54,39), 114: ("points",71),
    115: ("count",784,16,200), 116: ("cost",1), 117: ("plan parts","2/1/0",3),
    118: ("count",677), 119: ("ways",7), 120: ("ties",6),
}
# One token per target in the same order. "-" means no extra condition.
SCOPES = {
    1:"- 4", 10:"4 4 4", 11:"3", 13:"- CJAB", 15:"- 4", 18:"BCJA",
    24:"BJCA", 25:"- - BCJA", 26:"2", 27:"2 2", 31:"- BCJA", 35:"- - 33",
    36:"3 3", 42:"- - 3", 43:"- omit", 46:"4", 49:"- BCJA", 50:"2 3",
    51:"4 4", 53:"- - 33", 55:"22", 56:"22 33", 59:"- BJCA", 60:"33",
    62:"omit", 64:"- omit", 65:"omit - omit", 69:"omit", 71:"- 4", 77:"4",
    78:"33 33", 87:"5", 88:"33", 89:"33 33", 92:"3", 93:"- 5", 94:"- omit",
    103:"- omit", 105:"omit - -", 110:"3", 114:"5", 115:"- - 22", 116:"omit",
    117:"4", 118:"22", 120:"BCJA",
}
PRIVATE_ONLY = {
    29:"wkj7ac72sd2q", 37:"fue0xmzd96k0", 40:"isbna1g3zlpn", 47:"j9sqdrdmc6ax",
    70:"t67fwij9225v", 72:"qu9ao03ai4gq", 80:"n29x24jb3thd", 81:"uqukt3e6qqqj",
    101:"xngew89yydo5", 112:"j9x7aj2af3lp",
}
MISSING = {3,4,7,9,12,19,20,22,23,33,34,48,57,73,74,75,84,90,95,97}


def aggregate(t):
    assert t[1][0]-t[1][1] == 10 >= 8 and sum(t[10]) == 5 and sum(t[14]) == 4
    assert t[16][0]-t[16][1] == 256 > 250 and t[21][0] > max(t[21][1:])
    assert sum(r[0] == t[25][0][0] for r in t[25][1:]) == 1
    assert Fraction(2*t[35][2],sum(t[35][:2])) == Fraction(8,9) < Fraction(9,10)
    bare, dark, plate = t[42]
    assert Fraction(plate-dark,bare-dark) == Fraction(168,13)
    for j, result in [(45, Fraction(373,2)), (58,239)]:
        assert Fraction(sum(t[j][:2]),2)-t[j][2] == result
    assert sum(t[52]) == 81 and (t[53][0]-t[53][1])//2 == 384 > t[53][2]
    assert prod(t[65]) == 16 and sum(t[67]) == 229
    assert Fraction(*t[78]) == Fraction(5,151)
    assert t[79][1]-t[79][0] == 27 and sum(t[89])//2 == 294
    for j in (86,104):
        losses = [Fraction(a,b) for a,b in zip(t[j][::2],t[j][1::2])]
        assert losses.index(max(losses)) == 1
    assert t[93][1]-t[93][0] == 6 and sum(t[105][::2]) == 9 <= 10
    assert sorted(power-t[108][2] for power in t[108][:2]) == [156,236]
    assert t[113][1]-t[113][0] == -15 and sum(t[115][:2])//2-t[115][2] == 200


def links(questions, blind, answers, private, data, results, current, shared, subjects):
    by_id = {x["id"]:x for x in questions}
    assert len(by_id) == len(questions) == len(blind) == len(answers) == 120
    assert set(answers) == set(by_id) == {x["id"] for x in blind}
    assert {blind[j-1]["id"]:v for j,v in PRIVATE_ONLY.items()} == private
    assert len(FACTS) == 80 and len(DIAG) == 10 and len(PRIVATE_ONLY) == 10 and len(MISSING) == 20
    assert set(FACTS) | set(DIAG) | set(PRIVATE_ONLY) | MISSING == set(range(1,121))
    refs, direct, disagreements, flags = Counter(), set(), [], []
    totals, components, conditional = Counter(), {}, 0
    for j, redacted in enumerate(blind,1):
        qid = redacted["id"]
        q, answer = by_id[qid], answers[qid]
        assert set(q) - {"note"} == {"id","domain","objective","targets","justification"}
        equal(redacted, {k:v for k,v in q.items() if k not in ("targets","justification")})
        assert q["justification"].strip() and answer["reason"].strip()
        assert set(answer) == {"targets","reason","ambiguous"} and type(answer["ambiguous"]) is bool
        targets = answer["targets"]
        assert len(targets) == len(set(targets)) <= 3
        assert len(q["targets"]) == len(set(q["targets"])) <= 3
        if set(targets) != set(q["targets"]):
            disagreements.append((qid, targets, q["targets"]))
        if answer["ambiguous"]:
            flags.append(qid)
        for i in targets + q["targets"]:
            assert i in shared and subjects[i] == q["domain"]
        refs.update(targets)
        totals[q["domain"],len(targets)] += 1
        if len(targets) == 1:
            direct.add(targets[0])
        if j in PRIVATE_ONLY:
            i = PRIVATE_ONLY[j]
            assert not targets and i not in shared and q["domain"] == subjects[i]
            assert current[i]["status"] != "unresolved"
        elif j in MISSING:
            assert not targets
        elif j in DIAG:
            assert targets == [DIAG[j]] and current[DIAG[j]]["status"] == "unresolved"
        else:
            fields, *operands = FACTS[j]
            observed, assumptions = [], []
            for i in targets:
                assert current[i]["status"] != "unresolved"
                _, values, scope = results[i, int("updated" in data[i])]
                observed.extend(values[name] for name in fields.split())
                if scope:
                    conditional += 1
                    val, = scope.values()
                    assumptions.append("omit" if "copy_ending" in scope else str(val))
                else:
                    assumptions.append("-")
            assert operands == observed, (qid, operands, observed)
            assert assumptions == (SCOPES[j].split() if j in SCOPES else ["-"]*len(targets))
            components[j] = observed
    print("Set disagreements:", disagreements, "Independent ambiguity flags:", flags)
    print("References to revised IDs:", sum(refs[k] for k in CHANGES), "in",
          sum(bool(set(a["targets"]) & set(CHANGES)) for a in answers.values()), "questions.")
    assert not disagreements and flags == ["lqtvoafbxpoi", "fphux0png2l7"]
    assert set(refs) == shared and sum(refs.values()) == 160
    assert (set(DIAG.values()) | set(CHANGES)) <= direct
    for domain in FIELDS:
        assert [totals[domain,n] for n in range(4)] == [6,8,6,4]
        assert sum(1 for i in private.values() if subjects[i]==domain) == 2
    aggregate(components)
    print("All 160 source links checked,", conditional, "conditional links.")
    print("Source reuse histogram (uses: distinct attempts)", dict(sorted(Counter(refs.values()).items())))

def sensitivity(cases, values):
    # The two alternate readings were logged before the author's key was seen.
    base, corrected = cases["xzwkf2zxxvht"][2:4]
    assert base[1] == corrected[1] == ""
    assert dict(corrected[0]) == dict(base[0]) | {"JACB":dict(base[0])["JACB"]+1}
    assert values["xzwkf2zxxvht",1][1]["loss"] == 38
    assert composition((14,8,"2","classes"))[1]["count"] == values["utkga5qi6pmk",1][1]["count"] == 200
    assert cases["utkga5qi6pmk"][3] == (18,8,"2","classes")
    print("Alternates on lqtvoafbxpoi and fphux0png2l7:", "38 and 200.")
    # Paired optical readings are a measured ratio, not a controlled intervention.
    bare = cases["yj6pk6804aqi"][2]
    plate = cases["poxsmusu28kx"][2]
    assert plate[0] == (8,4,5,2) and bare[0] == (8,5,5,2) and plate[1:3] == bare[1:3]
    isolated = light((*bare[:3],3))[1]["power"]
    assert isolated == 534 and Fraction(isolated-15,54-15) == Fraction(173,13)
    assert cases["oikjyj884kqs"][2][:3] == cases["zdzdhf0i80od"][2][:3]
    for regular, extra in [("gfiq6ysws1po","uflr4k1p2oic"),("jfa5wamyg9gq","wanfdnudc779"),
                           ("ikjcngbizdny","xk0qra9kxvhm"),("mxvmlc1vp17z","vdyg9o6lsk21"),
                           ("djc8s1bylp33","yd322lh9vkjx")]:
        assert cases[regular][2][0] == cases[extra][2][0]
        assert not cases[regular][2][1] and cases[extra][2][1]
    for full, trimmed in [("iwqqdh8b6zw2","fr2fbdb3vl1x"),("hmpm6z6aagnr","c4hw9gn7qkh5"),
                          ("ztm7qf60vil8","w2w6mz4e2rpb"),("r8rzdul3w4wr","scw5ldrdhsnd")]:
        a = cases[full][3] or cases[full][2]
        b = cases[trimmed][2]
        assert a[:-1] == b[:-1] and not a[-1] and b[-1]


def digit_parity(groups, labels, bits):
    """Exact retrospective test, conditioning on the odd-ID total per subject."""
    # Label totals (6,8,6,4) are fixed per subject. Count all assignments of
    # that subject's odd-ID markers to these groups, then convolve the tables.
    from math import comb
    capacities = (6, 8, 6, 4)
    weights = {(0,0,0,0): 1}
    denominator = 1
    for group in groups:
        n = sum(bits[j] for j in group)
        denominator *= comb(24,n)
        block = {}
        for a in range(7):
            for b in range(9):
                for c in range(7):
                    row = (a,b,c,n-a-b-c)
                    if 0 <= row[3] <= 4:
                        block[row] = prod(comb(total,k) for total,k in zip(capacities,row))
        assert sum(block.values()) == comb(24,n)
        merged = Counter()
        for (a,b,c,d), count in weights.items():
            for (e,f,g,h), ways in block.items():
                merged[a+e,b+f,c+g,d+h] += count*ways
        weights = merged
    assert sum(weights.values()) == denominator
    # With fixed margins, compare sum(O_j^2 / group_size_j) using integer
    # multipliers. This gives exactly the same upper tail as Pearson's test.
    def score(row):
        return sum((120//k)*v*v for k,v in zip((30,40,30,20),row))
    observed = tuple(sum(b for b,y in zip(bits,labels) if y==j) for j in range(4))
    assert observed == (25,11,15,15)
    threshold = score(observed)
    numerator = sum(count for row,count in weights.items() if score(row) >= threshold)
    print("Odd digits by cardinality:", observed, "exact stratified exploratory p", numerator/denominator)
    print("Post hoc cardinality guess correct:", observed[0]+40-observed[1], "of 120")


def cues(runs, qs, blind):
    # Metadata checks only. No retrieval implementation is used.
    ordered = sorted(qs, key=lambda q: q["id"])
    raw_ids = [r["id"] for r in runs]+[a["id"] for r in runs for a in r["attempts"]]+[q["id"] for q in qs]
    assert len(raw_ids) == len(set(raw_ids)) == 256
    assert all(re.fullmatch("[a-z][a-z0-9]{11}",i) for i in raw_ids)
    texts = [q["objective"]+" "+q.get("note","") for q in ordered]
    assert len(set(texts)) == len(texts)
    prompt_text = "\n".join(texts).lower()
    assert not any(i in prompt_text for i in raw_ids)
    assert not re.search(r"\b[ABCJ]{4}\b|\d/\d/\d|\d{6,}", "\n".join(texts))
    assert not re.search(r"\b(private|target|unresolved|shared|withheld)\b",prompt_text)
    assert all(len(r["attempts"])==3 if not r["share"] else 4<=len(r["attempts"])<=5 for r in runs)
    for domain in FIELDS:
        assert Counter(r["share"] for r in runs if r["domain"]==domain) == {True:4,False:1}
    stems = defaultdict(list)
    for q in qs:
        stems[q["domain"],q["objective"]].append(q)
    repeated = {k:g for k,g in stems.items() if len(g)>1}
    assert Counter(d for d,_ in repeated) == {d:3 for d in FIELDS}
    assert all(len({frozenset(x["targets"]) for x in g if x["targets"]}) >= 2 for g in repeated.values())
    assert all("note" in x for g in repeated.values() for x in g)
    print("Stems",len(stems),"repeated",len(repeated),"prompts in repeated groups",sum(map(len,repeated.values())))
    print("Note presence by target count",dict(sorted(Counter(len(x["targets"]) for x in qs if "note" in x).items())))
    print("Surface digits",Counter(re.findall(r"\d+",prompt_text)))
    print("Word counts >26 by cardinality",Counter(len(q["targets"]) for q,s in zip(ordered,texts)
                                                  if len(re.findall(r"\w+",s))>26))
    print("Why starters",Counter(len(q["targets"]) for q in ordered if q["objective"].startswith("Why")))
    print("Author targets lexically sorted", sum(q["targets"]==sorted(q["targets"]) for q in qs))
    print("Question order retained positions",sum(x["id"]==y["id"] for x,y in zip(blind,qs)))
    # Exploratory screen for a handful of simple ID features. Calibrate the
    # maximum Pearson statistic by shuffling cardinalities within each subject.
    labels = [len(x["targets"]) for x in ordered]
    counts = [labels.count(i) for i in range(4)]
    ids = [x["id"] for x in ordered]
    tests = {
        "first half alphabet":[k[0]<"n" for k in ids],
        "initial vowel":[k[0] in "aeiou" for k in ids],
        "last digit":[k[-1].isdigit() for k in ids],
        "odd digit count":[sum(c.isdigit() for c in k)%2 for k in ids],
        "at least 3 digits":[sum(c.isdigit() for c in k)>=3 for k in ids],
        "repeated character":[len(set(k))<len(k) for k in ids],
    }
    groups = [[j for j,q in enumerate(ordered) if q["domain"]==d] for d in sorted(FIELDS)]
    digit_parity(groups, labels, tests["odd digit count"])
    def statistic(label):
        out = {}
        for name, bits in tests.items():
            frac = sum(bits) / len(bits)
            observed = [0]*4
            for hit, y in zip(bits,label):
                observed[y] += hit
            out[name] = sum((n-frac*k)**2/(k*frac*(1-frac)) for n,k in zip(observed,counts))
        return out
    observed = statistic(labels)
    peak = max(observed.values())
    randomizer = random.Random(512)
    exceed = 1
    shuffled = labels.copy()
    for _ in range(1999):
        for indices in groups:
            mix = [labels[i] for i in indices]
            randomizer.shuffle(mix)
            for i,y in zip(indices,mix):
                shuffled[i] = y
        exceed += max(statistic(shuffled).values()) >= peak
    print("ID screen", {k:round(v,3) for k,v in observed.items()}, "exploratory max-statistic p",exceed/2000)


def main():
    start, cpu = perf_counter(), process_time()
    pin()
    cases = literal(AUTHOR / "oracle.py", "CASES")
    private = literal(AUTHOR / "controls.py", "PRIVATE")
    catalogue, blind, evidence, ans = map(read, (AUTHOR / "catalogue.json", HERE / "q.json",
                                                HERE / "evidence.json", HERE / "predictions.json"))
    assert set(catalogue) == {"runs","questions"}
    runs, qs = catalogue["runs"], catalogue["questions"]
    assert len(runs) == len(evidence) == 25
    equal(sorted(runs,key=lambda x:x["id"]), sorted(evidence,key=lambda x:x["id"]))
    data, values, current, shared, subjects = check_versions(runs,cases)
    links(qs,blind,ans,private,data,values,current,shared,subjects)
    sensitivity(cases,values)
    cues(runs,qs,blind)
    challenge_oracle(cases,data,values)
    pin()
    print(f"PASS {perf_counter()-start:.3f}s wall, {process_time()-cpu:.3f}s CPU")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Assertions are required.")
    sys.dont_write_bytecode = True
    main()
