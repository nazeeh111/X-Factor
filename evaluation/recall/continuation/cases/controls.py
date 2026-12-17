"""Run with python3 -IBS controls.py. No writes, model calls or network."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle

# Private questions intentionally have empty public target sets.
PRIVATE = {'b47rgvinvud0': 't67fwij9225v',
 'hd9ddoer2bt2': 'j9x7aj2af3lp',
 'ixbcrcwn6xre': 'n29x24jb3thd',
 'j6ih2t0ciu14': 'isbna1g3zlpn',
 'mhodgfznnxv8': 'fue0xmzd96k0',
 'p2ckucjyhj79': 'xngew89yydo5',
 'tjjlkisoobf4': 'j9sqdrdmc6ax',
 'u7hvqekffxlf': 'uqukt3e6qqqj',
 'vcsmm16d6qom': 'qu9ao03ai4gq',
 'z44z9npbjucv': 'wkj7ac72sd2q'}

FIELDS = {"combinatorics": "composition", "optics": "light", "engineering": "cut",
          "musicology": "chant", "socialchoice": "tour"}
PRINCIPAL = {"composition": "count", "light": "power", "cut": "points",
             "chant": "cost", "tour": "loss"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def exact(a, b):
    assert canonical(a) == canonical(b), (a, b)


# Alternative derivations use the raw input, with no verdicts or submitted certificates.
def check_composition(d):
    n, k, ban, stat = d
    assert n > 0 and k > 0 and k%2 == 0 and ban in ("", "1", "2", "3")
    assert stat in ("ordered", "fixed", "classes")

    def completions(left, word):
        empty = k - len(word)
        if not empty:
            if left == 0:
                yield word
            return
        low = max(1, left - 3*(empty-1))
        high = min(3, left - (empty-1))
        for part in range(low, high+1):
            if ban == str(part) and word.endswith(ban):
                continue
            yield from completions(left - part, word + str(part))

    words = set(completions(n, ""))
    pal = {w for w in words if w == w[::-1]}
    assert words and all(w[::-1] in words for w in words)
    assert (len(words) + len(pal)) % 2 == 0
    count = dict(fixed=len(pal), ordered=len(words), classes=(len(words)+len(pal))//2)[stat]
    first = min(pal if stat == "fixed" else words)
    return (first, dict(count=count, n=n, k=k, ban=ban),
            {"forbidden_join": 2*ban} if ban else {})


def check_light(d):
    amp, phase, gain, arm = d
    assert len(amp) == len(phase) == 4
    assert all(type(n) is int and n > 0 for n in amp+(gain,))
    assert all(q in range(4) for q in phase) and arm in range(5)
    # The tiny Gaussian integers are exactly representable.
    z = sum(a * (1j**q) * (-1 if i == arm else 1)
            for i, (a,q) in enumerate(zip(amp, phase), 1))
    x, y = int(z.real), int(z.imag)
    norm = z*z.conjugate()
    assert z == complex(x, y) and norm == int(norm.real)
    return (f"{x},{y}", dict(x=x, y=y, power=int(norm.real)*gain, gain=gain, arm=arm),
            {"half_wave_plate_in_path": arm} if arm else {})


def check_cut(d):
    length, widths, trim, points, quotas, limit = d
    assert len(widths) == len(points) == len(quotas) == 3
    assert widths[0] > widths[1] > widths[2] > 0 and trim > 0 and limit >= 0
    assert all(0 < q < 10 for q in quotas)
    # Extend feasible layouts one item at a time in nonincreasing length order.
    def append(p, start, tail, value):
        if sum(p):
            yield -value, tail, tuple(-c for c in p)
        if limit and sum(p) >= limit:
            return
        for j in range(start, 3):
            used = widths[j] + (trim if sum(p) else 0)
            if p[j] < quotas[j] and used <= tail:
                nxt = list(p)
                nxt[j] += 1
                yield from append(nxt, j, tail-used, value+points[j])

    neg, rem, counts = min(append((0,0,0), 0, length, 0))
    plan = "/".join(str(-c) for c in counts)
    return (plan, dict(plan=plan, points=-neg, length=length, tail=rem, cap=limit,
                       trim=trim, parts=-sum(counts)), {"piece_limit": limit} if limit else {})


def check_chant(d):
    a, b, gap, fee, omit = d
    assert set(a+b) <= set("UDH") and min(gap,fee) > 0 and type(omit) is bool
    end = len(b) - int(omit)
    # Generate every alignment by its paired sign positions. Gaps in a span
    # have all possible interleavings, represented by binomial coefficients.
    from math import comb
    spectrum = Counter()
    for k in range(1 + min(len(a), end)):
        base = gap * (len(a) + end - 2*k)
        for left in combinations(range(len(a)), k):
            for right in combinations(range(end), k):
                cost = base + fee * sum(a[i] != b[j] for i,j in zip(left, right))
                ways = 1
                u = v = -1
                for i, j in zip(left+(len(a),), right+(end,)):
                    x, y = i-u-1, j-v-1
                    ways *= comb(x+y, x)
                    u, v = i, j
                spectrum[cost] += ways
    best = min(spectrum)
    return (best, dict(cost=best, ways=spectrum[best], sub=fee, gap=gap, signs=end),
            {"copy_ending": "leave out the faint final sign"} if omit else {})


def check_tour(d):
    batch, late = d
    cards = [row for row,freq in batch for _ in range(freq)]
    if late:
        cards.append(late)
    assert all(sorted(row) == list("ABCJ") for row in cards)
    assert all(freq > 0 for _,freq in batch)
    pairs = Counter(p for row in cards for p in combinations(row, 2))

    # Appending j last incurs every objection to placing j after a predecessor.
    @lru_cache(None)
    def best(unplaced):
        if not unplaced:
            return 0, "", 1
        options = []
        for j in unplaced:
            rest = unplaced.replace(j, "")
            loss, partial, ways = best(rest)
            options.append((loss+sum(pairs[j,i] for i in rest), partial+j, ways))
        m, first, _ = min(options)
        return m, first, sum(v for cost,_,v in options if cost == m)

    loss, first, ways = best("ABCJ")
    return (first, dict(route=first, loss=loss, voters=len(cards), ties=ways),
            {"include_late_card": late} if late else {})


INDEPENDENT = {"composition": check_composition, "light": check_light, "cut": check_cut,
               "chant": check_chant, "tour": check_tour}


def check_failure(field, d, proposed, updated, v, diagnostic):
    if updated:
        if field == "composition":
            assert d[2]*2 in proposed and "forbidden join" in diagnostic
        elif field == "light":
            assert f"{v['x']},{v['y']}" != proposed and "phase log" in diagnostic
        elif field == "cut":
            p = list(map(int, proposed.split("/")))
            bare = sum(x*y for x,y in zip(p, d[1]))
            assert bare <= d[0] < bare + (sum(p)-1)*d[2] and "over the roll" in diagnostic
        elif field == "chant":
            assert proposed != v["cost"] and "sign 3" in diagnostic
        else:
            expanded = [row for row,m in d[0] for _ in range(m)] + [d[1]]
            score = sum(row.index(x) > row.index(y) for row in expanded
                        for x,y in combinations(proposed, 2))
            delta = score - v["loss"]
            assert delta > 0 and f"{delta} avoidable pair disagreements" in diagnostic
    elif field == "composition":
        assert len(proposed) == d[1] and sum(map(int, proposed)) != d[0]
        assert "do not sum" in diagnostic
    elif field == "light":
        assert proposed == f"{sum(d[0])},0" and "phase offsets" in diagnostic
    elif field == "cut":
        p = list(map(int, proposed.split("/")))
        assert sum(x*y for x,y in zip(p,d[1])) == d[0] and sum(p)>1
        assert "over the roll" in diagnostic
    elif field == "chant":
        a,b,_,fee,_ = d
        assert len(a) == len(b)
        assert proposed == fee*sum(x != y for x,y in zip(a,b)) > v["cost"]
        assert "gaps" in diagnostic
    else:
        first = Counter(row[0] for row,m in d[0] for _ in range(m))
        assert proposed == "".join(sorted("ABCJ", key=lambda x: -first[x]))
        assert "first choices" in diagnostic


def validate_check(ch):
    assert ch["status"] in {"partial", "conditional", "unresolved"}
    expected = {"status", "detail"}
    if ch["status"] != "unresolved":
        expected.add("verified_claim")
    if ch["status"] == "conditional":
        expected.add("assumptions")
        assert type(ch["assumptions"]) is dict and ch["assumptions"]
        assert len(json.dumps(ch["assumptions"])) <= 350
    assert set(ch) == expected
    for key in expected - {"assumptions"}:
        assert type(ch[key]) is str and 0 < len(ch[key]) <= 350
    return ch["status"] != "unresolved"


def mutations(cert, correct):
    # Include numerical equality across JSON types, string variants and
    # structurally inappropriate inputs. Never call a genuine answer a mutation.
    bad = [False, True, None, {}, [], "", 0.0, 1.0, " "+str(cert), str(cert)+" "]
    if type(cert) is int:
        bad.extend([str(cert), float(cert), cert+1, cert-1, correct+1,
                    correct-1, str(correct), float(correct)])
    else:
        bad.extend([0, 1, cert[1:], cert[::-1], cert+"0", correct+"!", correct[:-1]])
        if cert.isdigit():
            bad.append(int(cert))
    seen = set()
    for x in bad:
        k = canonical(x)
        if k not in seen and k not in (canonical(cert), canonical(correct)):
            seen.add(k)
            yield x


def main():
    assert __debug__
    wall, cpu = perf_counter(), process_time()
    test = json.loads((HERE/"catalogue.json").read_text(encoding="utf8"))
    assert set(test) == {"runs", "questions"}
    runs, qs = test["runs"], test["questions"]
    assert len(runs) == 25 and len(qs) == 120
    identifiers, raw = set(), set()
    current, trial, share, domains = {}, {}, {}, {}
    withdrawals, active, former = defaultdict(set), defaultdict(set), []
    revisions, pilots, specials = Counter(), Counter(), set()
    stats, count_bad = Counter(), 0

    def register(row):
        i = row["id"]
        assert re.fullmatch("[a-z][a-z0-9]{11}", i) and i not in identifiers
        assert i not in {"reader", "researchruns"}
        identifiers.add(i)
        return i

    for r in runs:
        assert set(r) == {"id", "domain", "objective", "share", "attempts"}
        register(r)
        assert type(r["share"]) is bool and r["objective"] and 3 <= len(r["attempts"]) <= 6
        domain = r["domain"]
        for a in r["attempts"]:
            i = register(a)
            assert set(a) in ({"id", "certificate", "check"}, {"id", "certificate", "check", "updated"})
            field, label, old, new, texts = oracle.CASES[i]
            assert field == FIELDS[domain] and label
            assert ("updated" in a) == (new is not None)
            assert len(texts) == (1 + int(new is not None))
            c = a["certificate"]
            assert type(c) in (int, str)
            trial[i], domains[i], share[i] = a, domain, r["share"]
            current[i] = a.get("updated", a["check"])
            if new is not None:
                changed = [j for j,(p,q) in enumerate(zip(old,new)) if p != q]
                assert len(old) == len(new) and len(changed) == 1
                assert changed[0] in {"composition":{2}, "light":{1,2}, "cut":{2,3},
                                      "chant":{1,3}, "tour":{0}}[field]
                assert r["share"] and a["check"]["status"] != "unresolved"
                if current[i]["status"] == "unresolved":
                    former.append(a["check"]["verified_claim"])
                    revisions[domain,"withdrawal"] += 1
                    specials.add(i)
                else:
                    assert a["check"]["verified_claim"] != current[i]["verified_claim"]
                    revisions[domain,"retained"] += 1
                    specials.add(i)
            if a["check"]["status"] == "unresolved":
                pilots[domain] += 1
                assert r["share"] and new is None
                specials.add(i)
            for rev, d in enumerate((old,new)):
                if d is None:
                    exact(oracle.verdict(i,c,True), a["check"])
                    continue
                assert (field,d) not in raw
                raw.add((field,d))
                check = a["updated" if rev else "check"]
                good = validate_check(check)
                result = oracle.verdict(i,c,bool(rev))
                exact(result, check)
                expected = INDEPENDENT[field](d)
                exact(oracle._SOLVE[field](d), expected)
                witness, values, scope = expected
                assert good == (type(c) is type(witness) and c == witness)
                ref = oracle.verdict(i, witness, bool(rev))
                assert validate_check(ref)
                assert ref["status"] == ("conditional" if scope else "partial")
                exact(ref.get("assumptions",{}),scope)
                fmt, method = texts[rev]
                assert "{"+PRINCIPAL[field]+"}" in fmt
                assert ref["verified_claim"] == fmt.format(**values)
                assert ref["detail"] == method.format(**values)
                if not good:
                    check_failure(field,d,c,rev,values,check["detail"])
                if good and check is current[i]:
                    active[domain].add(values[PRINCIPAL[field]])
                if good and current[i]["status"] == "unresolved":
                    withdrawals[domain].add(values[PRINCIPAL[field]])
                for bad in mutations(c, witness):
                    denied = oracle.verdict(i,bad,bool(rev))
                    assert not validate_check(denied)
                    count_bad += 1
                # Rejections must never change a later invocation.
                result["detail"] = "edited by caller"
                result.get("assumptions",{}).clear()
                exact(oracle.verdict(i,c,bool(rev)),check)
            exact(oracle.verdict(i,c),a["check"])
            stats[current[i]["status"]] += 1
    assert set(trial) == set(oracle.CASES) and len(trial) == 111 and len(raw) == 121
    assert len(former) == 5 and not any(s in canonical(current) for s in former)
    assert stats == Counter(partial=66, conditional=35, unresolved=10)
    assert not validate_check(oracle.verdict("unknown",1))
    assert len(PRIVATE) == len(set(PRIVATE.values())) == 10
    referred, direct, paired, seen = set(), set(), defaultdict(list), set()
    for q in qs:
        j = register(q)
        domain = q["domain"]
        assert domain in FIELDS and q["objective"] and q["justification"]
        assert set(q)-{"note"} == {"id","domain","objective","targets","justification"}
        note = q.get("note","")
        assert type(note) is str and ("note" not in q or note.strip())
        pair = q["objective"],note
        assert pair not in seen
        seen.add(pair)
        assert type(q["targets"]) is list
        goals = frozenset(q["targets"])
        assert len(goals) == len(q["targets"]) <= 3
        assert all(share[k] and domains[k] == domain for k in goals)
        if goals and note:
            paired[domain,q["objective"]].append((note,goals))
        if j in PRIVATE:
            k = PRIVATE[j]
            assert not goals and not share[k] and domains[k] == domain
            assert current[k]["status"] != "unresolved"
        if len(goals) == 1:
            direct.update(goals)
        referred.update(goals)
    assert set(PRIVATE) <= {q["id"] for q in qs}
    assert referred == {i for i in trial if share[i]}
    assert specials <= direct and len(specials) == 15
    assert not any(i in canonical(seen_pair) for seen_pair in seen for i in identifiers)
    total_pairs = 0
    for domain in FIELDS:
        assert active[domain].isdisjoint(withdrawals[domain]) and len(withdrawals[domain]) == 1
        assert revisions[domain,"withdrawal"] == revisions[domain,"retained"] == pilots[domain] == 1
        assert Counter(r["share"] for r in runs if r["domain"] == domain) == {True:4, False:1}
        group = [q for q in qs if q["domain"] == domain]
        assert Counter(len(q["targets"]) for q in group) == {0:6,1:8,2:6,3:4}
        assert sum(q["id"] in PRIVATE for q in group) == 2
        assert any(share[i] and domains[i] == domain and c["status"] == "conditional"
                   for i,c in current.items())
        pairs = sum(len({t for _,t in items}) >= 2 for (d,_),items in paired.items() if d == domain)
        assert pairs >= 2
        total_pairs += pairs
    print(f"{len(runs)} runs, {len(trial)} attempts, {len(raw)} distinct input versions")
    print(f"{len(qs)} questions, {len(referred)} shared attempts used, {total_pairs} note contrasts")
    print(f"{count_bad} certificate mutations rejected. Checks passed.")
    print(f"Elapsed {perf_counter()-wall:.3f} s, CPU {process_time()-cpu:.3f} s")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization to keep assertions enabled.")
    main()
