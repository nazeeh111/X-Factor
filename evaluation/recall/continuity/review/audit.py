"""Independent verification of the supplied synthetic evidence. Run python3 -IBS audit.py."""
import ast
import json
import re
import sys
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from time import process_time, perf_counter

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "cases"
SEALS = HERE.parent
NAMES = dict(m="mathematics", p="physics", e="engineering", l="linguistics", g="geography")
AUTHOR_SHA = "f62e4f73ebcec594a1702befe736c2c0b7c1b0d2459479f6a7117122772a76d7"
READER_SHA = "5c6af67ab5895b368c611f1792a8959be34aa96dc23ecfa69e790698975a1b04"
START, CPU = perf_counter(), process_time()


def unique(items):
    out = {}
    for k, v in items:
        assert k not in out, k
        out[k] = v
    return out


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def packet():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled.")
    for file, seal in [
        ("q.json", "5f1f67490be1da5cdc62ad816521eda07a59ea526d57bc02eb5441fb3be3f184"),
        ("evidence.json", "99511c441e70dfae512b6bebc391782dd29f1181a88356b1986c9ea10b8cb850"),
        ("instructions.md", "07bb5810f8530b0fad7df65593040ed2fdcdfbe67282c951f2be40759fecd3e5"),
        ("notes.md", "57a1b77700068dfc9b46f40ee8a374e66d72afa8855315d2e224fa19c46b6516"),
        ("audit.md", "7ec9d889800e1c70e97d7aef28c653007e65cd6fd466c34ca732f50cf1d0a4f1"),
        ("predictions.json", READER_SHA),
    ]:
        assert digest(HERE / file) == seal, file
    assert (SEALS / "reader.sha256").read_bytes() == f"{READER_SHA}  review/predictions.json\n".encode()
    assert (SEALS / "commitment.sha256").read_bytes() == f"{AUTHOR_SHA}  cases/SHA256SUMS\n".encode()
    assert digest(SOURCE / "SHA256SUMS") == AUTHOR_SHA
    files = ("README.md", "catalogue.json", "controls.py", "oracle.py")
    assert (SOURCE / "SHA256SUMS").read_bytes() == "".join(
        f"{digest(SOURCE / file)}  {file}\n" for file in files).encode()
    # Read the input literal without importing or calling the author's code.
    module = ast.parse((SOURCE / "oracle.py").read_bytes())
    data, = [node.value for node in module.body if isinstance(node, ast.Assign)
             and node.targets[0].id == "_INPUTS"]
    rows = ast.literal_eval(data)
    assert len(rows) == len(data.keys) == 75
    return rows, read(SOURCE / "catalogue.json"), read(HERE / "predictions.json")


def rings(record):
    name, n, k, b, stride, flip, provisional = record
    bits = (1 << n) - 1

    def turn(mask, i):
        return ((mask << i) & bits) | (mask >> (n - i))

    # A shift by 1..b detecting a collision is exactly a forbidden distance.
    words = {x for x in range(1 << n) if x.bit_count() == k
             and all((x & turn(x, j)) == 0 for j in range(1, b + 1))}
    def components(axis):
        unseen = words.copy()
        count = 0
        while unseen:
            count += 1
            todo = [unseen.pop()]
            while todo:
                x = todo.pop()
                children = [turn(x, stride)]
                if flip:
                    # Reverse bits about the seam, then rotate to the specified axis.
                    children.append(turn(int(format(x, f"0{n}b")[::-1], 2), axis))
                for child in children:
                    assert child in words
                    if child in unseen:
                        unseen.remove(child)
                        todo.append(child)
        return count

    classes = components(1)
    if stride == 2 and flip:
        print("  Flip baseline and alternative across the seam", name, n, k, classes, components(0))
    rule = ("all rotations" if stride == 1 else "even-slot rotations") + (
        " with flips" if flip else " without flips")
    assumptions = {"mount": f"The drawing permits {rule}."} if provisional else {}
    tokens = [name, rule, "one blank" if b == 1 else "two blanks"]
    return len(words), [k,n,classes], [len(words)], tokens, assumptions


def ripples(record):
    name, depth, span, unit, feature, legs, rate, pairs = record
    assert unit in ("mm", "cm") and legs in (1,2)
    previous = -1
    ticks = set()
    for a, b in pairs:
        assert previous < a < b
        ticks.update(range(a, b))
        previous = b
    metres = F(span, 1000 if unit == "mm" else 100) * legs * len(pairs)
    speed = metres * 100 / F(len(ticks), rate)
    p = {}
    if feature == "crest":
        p["phase"] = "The marked crest keeps its identity between timing marks."
    if legs == 2:
        p["reflection"] = "One return path covers twice the reach with no end delay."
    tokens = [name, feature, "direct" if legs == 1 else "echo", f"{unit} reach", "frames/s"]
    return len(ticks), [depth,span,len(pairs),rate,speed], [metres*100,len(ticks)], tokens, p


def storage(record, at_end=False):
    name, shift, first, size, schedule = record
    # One queue item represents an individual tile. Unused removals do nothing.
    rack = deque()
    peak = 0
    for arrivals, spaces in schedule:
        events = ["delivery", "collection"]
        if first == "collection":
            events.reverse()
        for event in events:
            if event == "delivery":
                for _ in range(arrivals):
                    rack.append(1)
            else:
                for _ in range(spaces):
                    if rack:
                        rack.popleft()
            if not at_end:
                peak = max(peak, len(rack))
        peak = max(peak, len(rack))
    bays = len(range(0, peak, size))
    assert (bays-1)*size < peak <= bays*size
    p = {"timing": "Each cart leaves before the next delivery is unloaded in its cycle."} if first == "collection" else {}
    return peak, [len(schedule),size,peak,bays], [], [name,shift,first+" first"], p


def words(record, vowels="aeiou"):
    name, part, particle, linked, lines = record
    successor = None
    initials = Counter()
    for line in reversed(lines):
        if not linked:
            successor = None
        for word in reversed(line.split()):
            if word == particle and successor is not None:
                initials[successor] += 1
            successor = word[0]
    hits = sum(initials[x] for x in vowels)
    total = sum(initials.values())
    p = {"phrasing": "The singer runs across all written line breaks."} if linked else {}
    return hits, [len(lines),hits,total,F(hits,total)], [], [name,part,"particle "+particle,
        "linked lines" if linked else "separate lines"], p


def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def edges(points):
    return list(zip(points[-1:] + points[:-1], points))


def segment(a,b,c):
    return orient(a,b,c) == 0 and all(min(u,v) <= t <= max(u,v) for u,v,t in zip(a,b,c))


def intersects(a,b,c,d):
    if any((segment(a,b,c), segment(a,b,d), segment(c,d,a), segment(c,d,b))):
        return True
    return orient(a,b,c)*orient(a,b,d) < 0 and orient(c,d,a)*orient(c,d,b) < 0


def lattice(poly):
    segments = edges(poly)
    assert len(poly) == len(set(poly))
    for i, (a,b) in enumerate(segments):
        for c,d in segments[i+1:]:
            if {a,b}.isdisjoint({c,d}):
                assert not intersects(a,b,c,d)

    def classify(point):
        x, y = point
        crossings = 0
        for a,b in segments:
            if segment(a,b,point):
                return "boundary"
            if (a[1] > y) != (b[1] > y):
                if (orient(a,b,point) > 0) == (b[1] > a[1]):
                    crossings += 1
        return "inside" if crossings % 2 else "outside"

    xs, ys = zip(*poly)
    counts = Counter(classify((x,y)) for x in range(min(xs), max(xs)+1)
                     for y in range(min(ys), max(ys)+1))
    # Pick's theorem for a simple lattice polygon.
    return 2*counts["inside"] + counts["boundary"] - 2, classify


def flats(record):
    site, bank, kind, stage, scale, assumed, poly, pond = record
    cert, classify = lattice(poly)
    w, h = pond
    box = [(2,2),(2+w,2),(2+w,2+h),(2,2+h)]
    assert all(classify(c) == "inside" for c in box)
    assert all(not intersects(a,b,c,d) for a,b in edges(box) for c,d in edges(poly))
    net = (F(cert,2) - w*h) * F(scale,100)**2
    p = {"scale": f"The survey interval is {scale} m on both axes."} if assumed else {}
    tokens = [site,bank,kind,stage,"inferred" if assumed else "measured"]
    return cert, [scale,net], [len(poly),F(cert,2),w*h], tokens, p


CALC = dict(m=rings,p=ripples,e=storage,l=words,g=flats)


def wrong_original(kind,v):
    if kind == "m":
        # Linear spacing omits the seam. Dynamic program with a cooldown.
        _,n,k,gap,*_ = v
        ways = Counter({(0,0):1})
        for _ in range(n):
            nxt = Counter()
            for (holes,delay), count in ways.items():
                nxt[holes,max(0,delay-1)] += count
                if not delay:
                    nxt[holes+1,gap] += count
            ways = nxt
        return sum(c for (h,_),c in ways.items() if h == k)
    if kind == "p":
        return sum(len(range(start, stop+1)) for start,stop in v[-1])
    if kind == "e":
        return storage(v,True)[0]
    if kind == "l":
        return words(v,"aeio")[0]
    return lattice(v[-2][:4]+v[-2][5:])[0]


def nums(s):
    return [F(x) for x in re.findall(r"\b[0-9]+(?:/[0-9]+)?\b",s)]

def validate(aid, a, values, record, check, amended):
    method, orig, revision, reason = values
    cert, claim, detail, words_needed, premise = CALC[method](record)
    text = check["detail"]
    if amended:
        assert text.startswith(reason + " ")
        text = text[len(reason)+1:]
    if cert != a["certificate"]:
        assert set(check) == {"status","detail"} and check["status"] == "unresolved"
        if not amended:
            assert a["certificate"] == wrong_original(method, orig)
        s = text
        assert nums(text) == {"m":claim[:2], "p":claim[:4], "e":claim[:2],
                              "l":claim[:1], "g":claim[:1]+detail[:1]}[method]
        assert dict(m="spacing test", p="elapsed frames", e="peak inventory",
                    l="vowel count", g="doubled area")[method] in text.lower()
        print("  Failed",aid,"revised" if amended else "initial",a["certificate"],"versus",cert)
    else:
        assert check["status"] == ("conditional" if premise else "partial")
        assert check.get("assumptions", {}) == premise
        assert set(check) == {"status","detail","verified_claim"} | ({"assumptions"} if premise else set())
        s = check["verified_claim"]
        assert nums(s) == claim, (aid,nums(s),claim)
        assert nums(text) == detail, (aid,nums(text),detail)
        assert dict(m="distinct patterns",p="cm/s",e="rack bays",l="contexts",g="hectares")[method] in s
    assert all(token in s for token in words_needed), (aid,s,words_needed)
    return cert, claim


def scope(method,v):
    if method == "m":
        return v[:6]
    if method == "p":
        name, depth, reach, unit, marker, legs, rate, transits = v
        return name,depth,reach*(10 if unit == "cm" else 1),marker,legs,rate,len(transits)
    if method in "el":
        return v[:4]+(len(v[-1]),)
    return v[:6]


# Conditions transcribed from each negative in the blind question order.
# None leaves an unspecified coordinate free, even if the author fixed it.
NEGATIVE = {
    3: ("Mere","east","spring","high",25,False),
    4: ("Mere","west","neap","high",None,None),
    5: ("Neri","verse","ri",False,5),
    12: ("Spit",25,None,"envelope",2,None,3),
    15: ("Sable","night","delivery",6,8),
    23: ("Finch","morning","collection",None,8),
    24: ("Luma","verse","ra",False,5),
    28: ("Sable","night","collection",None,8),
    30: ("Fen","east","spring","high",None,False),
    35: ("Willow",12,3,2,None,True),
    42: ("Cove",25,400,"envelope",1,None,None),
    49: ("Luma","verse","ra",True,None),
    50: ("Reed",14,5,None,2,True),
    51: ("Luma","verse","ri",False,4),
    53: ("Willow",16,4,2,None,True),
    60: ("Luma","refrain","ri",True,None),
    62: ("Finch","evening","delivery",None,8),
    64: ("Willow",14,4,None,1,False),
    70: ("Spit",20,None,"crest",1,120,None),
    73: ("Spit",20,300,"envelope",2,None,4),
    76: ("Mere","east","neap","low",None,False),
    79: ("Reed",12,4,None,2,False),
    80: ("Fen","east","spring","low",20,True),
    81: ("Cove",30,400,"envelope",1,None,None),
    83: ("Sable","evening","delivery",None,8)
}
# Exact diagnostic requests from the pre-disclosure reading.
DIAG = {10,17,20,29,37,46,48,69,72,74}
CHANGES = {
    "hq0webnltbha": (3,), "p1afp9bgxkea": (5,), "msd3tniu61nw": (7,), "v64d50lgx50m": (6,),
    "f9b7u2s3c7uy": (4,), "dxz9jgngoyxb": (3,), "en2x2ld7gb88": (4,), "ke9fe6gtitkp": (4,),
    "i75mnay2uozm": (6,), "nlplhefsldew": (4,5),
}


def review_attempts(raw, runs):
    attempts = unique((a["id"],(r,a)) for r in runs for a in r["attempts"])
    assert attempts.keys() == raw.keys()
    counts = Counter()
    values = {}
    seen = set()
    for aid, (run,a) in attempts.items():
        method, orig, rev, why = raw[aid]
        assert run["domain"] == NAMES[method] and type(a["certificate"]) is int
        assert (rev is not None) == bool(why) == ("updated" in a) == (aid in CHANGES)
        snap = validate(aid,a,raw[aid],orig,a["check"],False)
        if rev:
            assert run["share"] and len(rev) == len(orig)
            assert tuple(i for i,(a1,a2) in enumerate(zip(orig,rev)) if a1 != a2) == CHANGES[aid]
            assert a["check"]["status"] != "unresolved"
            new = validate(aid,a,raw[aid],rev,a["updated"],True)
            if a["updated"]["status"] != "unresolved":
                assert new[0] == snap[0] and new[1] != snap[1]
                print("  Kept", aid, snap[1][-1],"to",new[1][-1])
            snap = new
        current = a.get("updated",a["check"])
        item = (method, scope(method,rev or orig))
        assert item not in seen
        seen.add(item)
        counts[run["share"],current["status"]] += 1
        if current["status"] != "unresolved":
            values[aid] = snap[1]
    print("Current records", counts)
    assert counts[True,"conditional"] == 21 and counts[True,"partial"] == 29
    assert len(values) == 65 and counts[True,"unresolved"] == 10
    return attempts, values


def negatives(no,q,raw,attempts):
    expected = NEGATIVE[no]
    def applies(key):
        assert len(key) == len(expected)
        return all(x is None or x == y for x,y in zip(expected,key))
    now, was = [], []
    for uid,(m,orig,rev,reason) in raw.items():
        if NAMES[m] != q["domain"]:
            continue
        if applies(scope(m,rev or orig)):
            now.append(uid)
        if applies(scope(m,orig)):
            was.append(uid)
    assert len(now) < 2 and all(not attempts[uid][0]["share"] for uid in now), (no,now)
    if now:
        assert now == was
        return "private"
    if was:
        assert len(was) == 1 and was[0] in CHANGES
        return "old premise"
    return "absent"


def verify_targets(cat,pred,raw,attempts):
    byid = lambda a: unique((r["id"],r) for r in a)
    qs = read(HERE / "q.json")
    runs = read(HERE / "evidence.json")
    assert byid(runs) == byid(cat["runs"])
    stripped = [{k:v for k,v in q.items() if k not in ("targets","justification")}
                for q in cat["questions"]]
    assert byid(stripped) == byid(qs)
    assert len(qs) == len(pred) == len(cat["questions"]) == 100
    assert len(runs) == len(cat["runs"]) == 20
    author = byid(cat["questions"])
    assert author.keys() == pred.keys()
    all_ids = list(author) + list(attempts) + list(byid(runs))
    assert len(set(all_ids)) == 195 and all(re.fullmatch("[a-z][a-z0-9]{11}",s) for s in all_ids)
    assert len(set((q["objective"],q.get("note")) for q in qs)) == 100
    assert all(type(r["share"]) is bool and len(r["attempts"]) == (4 if r["share"] else 3) for r in runs)
    assert Counter((r["domain"],r["share"]) for r in runs) == {
        (d,flag):(3 if flag else 1) for d in NAMES.values() for flag in [False,True]}
    use = Counter()
    mix = defaultdict(Counter)
    stems = defaultdict(list)
    cues = Counter()
    bad = []
    flagged = []
    negative_groups = defaultdict(list)
    order_only = 0
    for n,q in enumerate(qs,1):
        t = author[q["id"]]["targets"]
        guess = pred[q["id"]]
        assert type(guess["ambiguous"]) == bool
        if guess["ambiguous"]:
            flagged.append((n,q["id"]))
        if set(t) != set(guess["targets"]):
            bad.append(q["id"])
        if t != guess["targets"] and set(t) == set(guess["targets"]):
            order_only += 1
        assert len(set(t)) == len(t) <= 3
        mix[q["domain"]][len(t)] += 1
        use.update(t)
        assert (not t) == (n in NEGATIVE)
        if not t:
            result = negatives(n,q,raw,attempts)
            assert ("private" in author[q["id"]]["justification"]) == (result == "private")
            negative_groups[result].append(n)
        if n in DIAG:
            assert len(t) == 1
        for uid in t:
            run,a = attempts[uid]
            assert run["share"] and run["domain"] == q["domain"]
            active = a.get("updated",a["check"])
            assert (active["status"] == "unresolved") == (n in DIAG)
            if n not in DIAG:
                assert active["verified_claim"]
        stem = q["objective"]
        s = stem+" "+q.get("note","")
        assert not any(uid in s for uid in all_ids)
        assert not any(ord(ch) > 126 or ord(ch) < 32 for ch in s)
        assert not re.search(r"\b(private|shared|withdrawn|unresolved|conditional|superseded)\b",s,re.I)
        if "note" in q:
            stems[stem].append(frozenset(t))
            cues["note",len(t)] += 1
        if stem.startswith(("Why ","Where ")):
            cues["why/where",n in DIAG] += 1
        if stem.startswith("Rank "):
            cues["rank",len(t)] += 1
        if not stem.endswith("?"):
            cues["other punctuation",len(t)] += 1
    print("Set disagreements",bad,"order only",order_only,"reader flags",flagged)
    assert not bad
    assert set(use) == {uid for uid,(r,a) in attempts.items() if r["share"]}
    assert len(set(NAMES.values())) == len(mix) == 5
    assert all(x == {0:5,1:10,2:3,3:2} for x in mix.values())
    assert len(stems) == 10 and all(len(s) == len(set(s)) for s in stems.values())
    print("Negative classes by reader ordinal",dict(negative_groups))
    print("Shared attempt reuse", Counter(use.values()), "total links",sum(use.values()))
    print("Notes and wording counts",dict(cues))
    print("Positions shared by aligned characters in question and attempt IDs",
          [sum(q["id"][i]==uid[i] for q in cat["questions"] for uid in q["targets"]) for i in range(12)])
    print("Distinct question stems",len(set(q["objective"] for q in qs)))
    return qs

def combinations_and_thresholds(qs,pred,results):
    # Preserve the blind reader order for directional comparisons.
    table = {i:[results.get(x) for x in pred[q["id"]]["targets"]] for i,q in enumerate(qs,1)}
    final = lambda n:[v[-1] for v in table[n]]
    spare = lambda n:[a[1]*a[-1]-a[-2] for a in table[n]]
    cases = {}
    a,b,c = final(2)
    cases[2] = a > b > c
    cases[8] = sum(final(8)) == F(4183,200)
    a,b = final(13)
    cases[13] = a-b == 6
    a,b = final(21)
    cases[21] = b-a == F(1000,133)
    a,b = final(25)
    cases[25] = a-b == F(13,72)
    a,b = final(32)
    cases[32] = a-b == 14
    cases[33] = final(33) == [7,8,16]
    a,b = final(36)
    cases[36] = b-a == 1
    a,b = final(39)
    cases[39] = abs(a-b) == F(1,7)
    cases[40] = sum(final(40)) == 36
    cases[43] = [v[-2:] for v in table[43]] == [[24,5],[20,4]]
    a,b = final(47)
    cases[47] = a-b == F(5,18)
    cases[55] = [v[-2:] for v in table[55]] == [[30,5],[30,8]]
    a,b = final(57)
    cases[57] = a-b == F(51,16)
    a,b,c = final(59)
    cases[59] = a < b < c
    a,b = final(63)
    cases[63] = b-a == F(475200,259979)
    cases[75] = spare(75) == [0,0,1]
    cases[78] = final(78) == [4,14]
    a,b = final(82)
    cases[82] = b-a == F(32000,12909)
    a,b,c = final(87)
    cases[87] = a > b > c
    a,b,c = final(89)
    cases[89] = b > c > a
    cases[91] = sum(final(91)) == 13
    cases[93] = F(sum(v[1] for v in table[93]),sum(v[2] for v in table[93])) == F(12,25)
    a,b = final(94)
    cases[94] = (a-b)*10000 == 200
    a,b = final(100)
    cases[100] = a/b == F(79,126)
    assert set(cases) == {i for i,t in table.items() if len(t)>1}
    assert all(cases.values()), [n for n,v in cases.items() if not v]
    assert spare(16) == [1] and table[41][0][1:3] == [5,10]
    assert final(44)[0]*10000 == F(155625,2)
    assert final(67)[0]-F(287,5) == F(17,1045)
    assert 5-final(68)[0] == F(1,32)
    assert final(85)[0] - F(17,20) == F(1,140)
    print("Exact multi-source checks",len(cases),"selected single-source checks",6)


def shortcut_checks(cat):
    from random import Random
    groups = defaultdict(list)
    positions = {}
    for run in cat["runs"]:
        for i,a in enumerate(run["attempts"],1):
            positions[a["id"]] = (i,a.get("updated",a["check"]))
    slots, failures, coincident = Counter(),Counter(),[]
    for q in cat["questions"]:
        groups[q["domain"]].append(q)
        objective = q["objective"]+" "+q.get("note","")
        for uid in q["targets"]:
            i,check = positions[uid]
            slots[i] += 1
            if check["status"] == "unresolved":
                failures[i] += 1
            elif nums(check["verified_claim"])[-1] in nums(objective):
                coincident.append((q["id"],uid))
    print("Link positions",slots,"diagnostic positions",failures,"number coincidences",coincident)
    weights = [[[sum(a == b for uid in qq["targets"] for a,b in zip(q["id"],uid))
                 for q in group] for qq in group] for group in groups.values()]
    observed = sum(row[i] for group in weights for i,row in enumerate(group))
    rng = Random(27481)
    totals = []
    for _ in range(5000):
        count = 0
        for group in weights:
            indices = list(range(len(group)))
            rng.shuffle(indices)
            count += sum(row[i] for row,i in zip(group,indices))
        totals.append(count)
    totals.sort()
    print("Aligned ID matches",observed,"permuted mean",sum(totals)/len(totals),
          "central 95 percent",totals[125],totals[4874])


def replay_pinned_author(cat):
    # Optional. Only replay the exact two reviewed sources. Keep execution
    # separate from the independent work and pre-load the verified local module.
    import types
    source = SOURCE / "oracle.py"
    checks = SOURCE / "controls.py"
    oracle_bytes, control_bytes = source.read_bytes(), checks.read_bytes()
    assert sha256(oracle_bytes).hexdigest() == "a5eea18ec4d099b63dc13e00d0fa19d732c2fe914ab265ec345de7662302bc89"
    assert sha256(control_bytes).hexdigest() == "7827b96eea2e0d22f9ad8fcf2f01115486251f63e8b2c99fea0ba6b4aa3bb526"
    oracle = types.ModuleType("oracle")
    oracle.__file__ = str(source)
    sys.modules["oracle"] = oracle
    exec(compile(oracle_bytes,str(source),"exec"),vars(oracle))
    tested = 0
    for run in cat["runs"]:
        for a in run["attempts"]:
            uid = a["id"]
            m,orig,_,_ = oracle._INPUTS[uid]
            cert = oracle._METHODS[m](orig)[0]
            assert oracle.verdict(uid,cert,False)["status"] in {"partial","conditional"}
            for flag in (0,1,None,"yes",[],{},1.0,"False"):
                out = oracle.verdict(uid,cert,flag)
                assert set(out) == {"status","detail"} and out["status"] == "unresolved"
                tested += 1
    print("Rejected mistyped flags with valid IDs and certificates",tested)
    exec(compile(control_bytes,str(checks),"exec"),{"__name__":"__main__","__file__":str(checks)})


def main():
    raw,cat,pred = packet()
    attempts,results = review_attempts(raw,cat["runs"])
    qs = verify_targets(cat,pred,raw,attempts)
    combinations_and_thresholds(qs,pred,results)
    shortcut_checks(cat)
    print("Independent checks passed",sys.version.split()[0],
          "CPU",round(process_time()-CPU,4),"elapsed",round(perf_counter()-START,4))
    if sys.argv[1:] == ["--exercise-author"]:
        replay_pinned_author(cat)


if __name__ == "__main__":
    main()
