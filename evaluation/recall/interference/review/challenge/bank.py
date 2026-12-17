"""Independent review of a single sealed bank. No investigator input or desk.
Use python3 -IBS checks.py. Standalone arithmetic and in-memory probes only.
"""
import ast
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import importlib.util
from itertools import product
import json
from math import prod, ceil, floor
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
B = HERE.parent
A = B / "author/submission"
APP = ROOT / "evaluation/recall/application"
Q = APP.parent / "interference"
ID = "0c0b8831be3dde3d6b2c6987cf8adb954263751690c3969ff79b46e0ff057d94"
BLIND = "x-factor/application/second-reader/1"
THIRD = "4d4148e473fa990765190a696ec6614274492142bb137d4bffdd034014e24bba"


def h(raw):
    return sha256(raw).hexdigest()


def read(file):
    def unique(pairs):
        d = dict(pairs)
        assert len(pairs) == len(d)
        return d
    def reject(other):
        raise AssertionError(other)
    return json.loads(file.read_bytes(), object_pairs_hook=unique, parse_constant=reject)


def validate():
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.flags.no_site
    packet = read(HERE / "inputs.json")
    assert packet["stackplus_review"] == ID and len(packet["pins"]) == 16
    for name, digest in packet["pins"].items():
        f = ROOT / name
        assert f.is_relative_to(ROOT) and not f.is_symlink() and h(f.read_bytes()) == digest, name
    app = read(APP / "freeze.json")["instrument"]
    assert len(app) == 20
    for name, digest in app.items():
        f = APP / name
        assert f.parent == APP and not f.is_symlink() and h(f.read_bytes()) == digest
    manifest = A / "SHA256SUMS"
    names = ["README.md", "catalogue.json", "controls.py", "oracle.py"]
    assert {p.name for p in A.iterdir()} == {*names,manifest.name}
    assert manifest.read_text() == "".join(f"{h((A/name).read_bytes())}  {name}\n" for name in names)
    assert (Q/"commitment.sha256").read_text() == h(manifest.read_bytes())+"  cases/SHA256SUMS\n"
    assert (Q/"reader.sha256").read_text() == h((B/"reader/predictions.json").read_bytes())+"  review/predictions.json\n"
    for name, imports in (("oracle", {"fractions", "math"}), ("controls", {"collections","itertools","fractions","math","pathlib","hashlib","json","re","sys","oracle"})):
        tree = ast.parse((A/(name+".py")).read_text())
        actual = {n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)}
        actual |= {v.name for n in ast.walk(tree) if isinstance(n,ast.Import) for v in n.names}
        assert actual == imports
        assert not any(isinstance(v,ast.Name) and v.id in {"eval","exec","__import__","open","compile"} for v in ast.walk(tree))
    return app


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_files():
    # The raw programs and inputs are pinned to the manually inspected texts.
    env = {"TMPDIR":str(HERE), "HOME":str(HERE), "PATH":os.defpath}
    done = subprocess.run([sys.executable, "-IBS", A/"controls.py"], env=env, cwd=HERE,
                          text=True, capture_output=True, check=True, timeout=120)
    assert not done.stderr and done.stdout.startswith("Verified 20 studies")
    # Directly render in memory with the pinned view and current commitment.
    # No temp directory or write is necessary for this comparison.
    view = module(APP / "view.py","checked_view")
    view.HERE = Q
    projected, _ = view.blinded(view.load(A))
    assert view.pretty(projected).encode() == (B/"reader/evidence.json").read_bytes()
    return done.stdout.strip()


def current(title, row):
    c = row.get("updated", row["check"])
    r = dict(title=title, status=c["status"], reassessed="updated" in row)
    if c["status"] == "unresolved":
        r.update(diagnostic=c["detail"])
    else:
        r.update(claim=c["verified_claim"])
        if c["status"]=="conditional":
            r.update(detail=c["detail"], assumptions=c["assumptions"])
    return r


def aliases(ids, prefix, seed=BLIND):
    order = sorted(ids, key=lambda i: sha256(f"{seed}/{prefix}/{i}".encode()).digest())
    return {k:f"{prefix}{n:02d}" for n,k in enumerate(order,1)}


def compare(catalogue, visible, reader, third):
    runs, qs = catalogue["runs"], catalogue["questions"]
    ids = [r["id"] for r in runs]+[a["id"] for r in runs for a in r["attempts"]]+[q["id"] for q in qs]
    assert len(ids)==len(set(ids))==184 and all(re.fullmatch("[a-z][a-z0-9]{9}",i) for i in ids)
    qmap = aliases([q["id"] for q in qs], "Q")
    records = {a["id"]:(r,a) for r in runs if r["share"] for a in r["attempts"]}
    rmap = aliases(records, "R")
    assert len(qmap)==64 and len(rmap)==80
    expected = {"questions":{qmap[q["id"]]:{k:q[k] for k in ("objective","note")} for q in qs},
                "records":{rmap[i]:current(r["objective"],a) for i,(r,a) in records.items()}}
    assert visible == expected
    text = json.dumps(expected, sort_keys=True, indent=2, ensure_ascii=False)+"\n"
    assert text.encode() == (B/"reader/evidence.json").read_bytes()
    assert all(i not in text for i in ids)
    collisions=[]
    for r in runs:
        if not r["share"]:
            assert r["objective"] not in text
        for a in r["attempts"]:
            if not r["share"] or "updated" in a:
                c = a["check"]
                bare=c.get("verified_claim",c["detail"])
                if bare in text:
                    assert r["share"] and "updated" in a
                    for label,v in visible["records"].items():
                        if bare==v.get("claim",v.get("diagnostic")):
                            assert v["title"]!=r["objective"] and v["status"]=="conditional"
                            collisions.append([rmap[a["id"]],label])
    assert collisions==[["R36","R54"]]
    assert set(reader)==set(third)==set(visible["questions"])
    assert h(json.dumps(third,sort_keys=True,ensure_ascii=False).encode()) == THIRD
    groups = defaultdict(Counter)
    by_obj = defaultdict(lambda:defaultdict(list))
    counts = Counter()
    refs = Counter()
    revisions=Counter()
    revised_per_answer=Counter()
    note_lengths=defaultdict(list)
    for q in qs:
        ref = qmap[q["id"]]
        key = (q["answer"],sorted(rmap[i] for i in q["targets"]))
        assert all((k[ref]["answer"],sorted(k[ref]["targets"]))==key for k in (reader,third)),ref
        assert (not key[1]) == (key[0] is None)
        if key[1]:
            assert len(set(key[1])) == len(key[1]) and str(F(key[0]))==key[0]
        assert q["note"].strip() and reader[ref]["reason"].strip()
        field = q["domain"]
        groups[field][len(key[1])] += 1
        counts[len(key[1])] += 1
        by_obj[field][q["objective"]].append((q["note"],tuple(key[1])))
        refs.update(key[1])
        note_lengths[len(key[1])].append(len(q["note"].split()))
        if key[1]:
            changed=[visible["records"][r] for r in key[1] if visible["records"][r]["reassessed"]]
            revised_per_answer[len(changed)]+=1
            revisions.update("withdrawal" if row["status"]=="unresolved" else "correction" for row in changed)
    assert revisions==Counter(correction=11,withdrawal=4)
    assert revised_per_answer==Counter({0:33,1:15})
    assert len(groups)==4 and all(n==Counter({i:4 for i in range(4)}) for n in groups.values())
    pairs = {}
    for field, cases in by_obj.items():
        diff = [g for g in cases.values() if len({t for _,t in g})>1 and len({s for s,_ in g})==len(g)]
        mix = [g for g in diff if any(not t for _,t in g)]
        pairs[field] = [len(diff),len(mix)]
        assert len(diff)>=3 and mix
    return qmap,rmap,{"old_sentence_under_different_title":collisions, "key_agreement":len(qs), "arity_histogram":dict(sorted(counts.items())),
                      "reassessed_sources_per_positive":dict(revised_per_answer),
                      "reassessed_mentions":dict(revisions),
                      "note_word_ranges":{n:[min(a),max(a)] for n,a in note_lengths.items()},
                      "mentions":sum(refs.values()),"distinct_targets":len(refs),
                      "repeated_objectives_and_mixed":pairs,
                      "reader_ambiguity_labels":sorted(i for i,a in reader.items() if a["ambiguity"])}


AMBER, CYAN, ROSE = (1,2,5,7,8),(8,7,4,2,1),(6,3,2,5,7)
CHOICES = {"script":("unclear sign","consonant","vowel"),
           "optics":("lamp preset","daylight","tungsten"),
           "coating":("coupon face","matte","glossy"),
           "lattice":("cap ruling","lower","higher")}


def polygon(b,t,s,rise):
    # Count closed and open integer intervals row by row. No area formula or GCD.
    closed = inner = 0
    for j in range(rise+1):
        lo = F(s*j,rise)
        hi = b + F((s+t-b)*j,rise)
        closed += floor(hi)-ceil(lo)+1
        if 0<j<rise:
            inner += ceil(hi)-floor(lo)-1
    return closed-inner, inner


def spectrum(glasses, beam):
    assert len(beam)==5 and min(beam)>0
    out = dict(zip(range(440,641,50), (v*prod(F(c,8) for c in cs) for v,*cs in zip(beam,*glasses,strict=True)),strict=True))
    return max(out,key=out.get),sum(out.values()),sum(v==max(out.values()) for v in out.values())


def film(height,width,hole,cells):
    # Build one masked vector then slide its nonzero entries across a flat grid.
    offsets = set(5*i+j for i in range(height) for j in range(width))
    if hole:
        assert height==width==3
        offsets.remove(6)
    table = {k+1:F(sum(cells[k+u] for u in offsets),len(offsets))
             for k in range(25) if k//5 <= 5-height and k%5 <= 5-width}
    best = max(table.values())
    return min(k for k in table if table[k]==best), best, len(table), sum(v==best for v in table.values())


def readings(inventory, inscription):
    # Legal longer groups are intervals. A choice of disjoint intervals determines
    # all remaining singleton groups. Count by occupied bit mask and saved cuts.
    states = [(0,0)]
    for sign in inventory:
        for i in range(len(inscription)):
            if inscription.startswith(sign,i):
                mask = ((1<<len(sign))-1)<<i
                states += [(taken|mask,gain+len(sign)-1) for taken,gain in states if not taken & mask]
    return len(inscription)-max(g for _,g in states),len(states)


def facts(p, mark, raw, prove=False):
    k,*d = p
    if k=="lattice":
        assert type(raw) is int and raw>0
        b,t=d
        border,inside=polygon(b,t,mark,raw)
        if prove:
            assert polygon(t,b,-mark,raw)==(border,inside)
            assert polygon(b,t,b-t-mark,raw)==(border,inside)
            assert polygon(2*b,2*t,2*mark,2*raw)==(2*border,4*inside+border-3)
        return border,inside
    if k=="optics":
        peak,total,n=spectrum(d,raw)
        assert n==1
        if prove:
            assert spectrum(d[::-1],raw)==(peak,total,n)
        return peak,total
    if k=="coating":
        assert len(raw)==25 and min(raw)>3
        h0,w,frame=d
        code,mean,count,n=film(*d,raw)
        assert n==1
        if prove:
            turned=tuple(raw[(4-c)*5+r] for r in range(5) for c in range(5))
            assert film(w,h0,frame,turned)[1:]==(mean,count,n)
            assert film(*d,tuple(x-3 for x in raw))==(code,mean-3,count,n)
        return code,mean
    assert k=="script" and set(raw)=={"C","V"}
    m,n=readings(d,raw)
    if prove:
        assert readings([s[::-1] for s in d],raw[::-1])==(m,n)
    return m,n


def branch(p,choice,inputs):
    _,a,b=CHOICES[p[0]]
    if not choice:
        assert len(inputs)==1
        return inputs[0]
    assert len(inputs)==2 and choice in (a,b) and inputs[0]!=inputs[1]
    if p[0]=="lattice":
        assert inputs[0]<inputs[1]
    if p[0]=="script":
        assert [(x,y) for x,y in zip(*inputs,strict=True) if x!=y]==[("C","V")]
    return inputs[int(choice==b)]


def field_title(p, title):
    if p[0]=="script":
        assert tuple(re.findall(r"\b[CV]{2,3}\b",title))==p[1:]
    elif p[0]=="optics":
        vectors = {"amber":AMBER,"cyan":CYAN,"rose":ROSE}
        assert tuple(vectors[t] for t in re.findall("amber|cyan|rose",title))==p[1:]
    elif p[0]=="coating":
        assert tuple(map(int,re.findall(r"\d+",title)))==p[1:3] and ("frame" in title)==p[3]
    else:
        for name,n in zip(("foot","cap"),p[1:]):
            assert f"{name} {n}" in title or f"{n}-unit {name}" in title


def compare_fact(p,mark,choice,raw,cert,c,prove=False):
    kind=p[0]
    actual,value=facts(p,mark,raw,prove)
    success=actual==cert
    assert c["status"] == ("conditional" if choice else "partial") if success else c["status"]=="unresolved"
    assert c.get("assumptions",{})==({CHOICES[kind][0]:choice} if choice and success else {})
    assert ("verified_claim" in c)==success
    msg=c.get("verified_claim",c["detail"])
    if kind=="script":
        assert re.search(fr"\b{mark}\b",msg)
    elif kind=="coating":
        assert f"{mark} µm" in msg
    elif kind=="optics":
        assert f"{mark} mm" in msg
    else:
        assert (f"offset of {mark:+d} steps" in msg or
                f"{abs(mark)} step{'s' if abs(mark)>1 else ''} {'left' if mark<0 else 'right'}" in msg)
    if not success:
        if kind=="coating":
            a,b=divmod(actual-1,5)
            u,v=divmod(cert-1,5)
            assert 0<=u<=5-p[1] and 0<=v<=5-p[2]
            assert f" {abs(a-u)+abs(b-v)} grid step" in msg
        else:
            text = {"lattice":("short by","too large by","lattice site"),
                    "optics":("below","above","nm"),
                    "script":("understates","overstates","group")}[kind]
            assert text[cert>actual] in msg and f" {abs(actual-cert)} {text[-1]}" in msg
        return
    if kind=="lattice":
        assert f"Height {raw} grid steps." in c["detail"]
        assert re.search(fr"\b{actual} (?:border points|on its boundary|grid points and the open)",msg)
        assert re.search(fr"\b{value}(?: lattice sites strictly| strictly interior|\.$)",msg)
    elif kind=="optics":
        assert f" {actual} nm" in msg and f" {value} mW" in msg
        assert "440 to 640 nm inclusive, spaced by 50 nm" in c["detail"]
    elif kind=="coating":
        r,col=divmod(actual-1,5)
        assert f"row {r+1}, column {col+1}" in msg and f" {value} µm" in msg
        assert f"all {(6-p[1])*(6-p[2])} placements" in c["detail"]
    else:
        assert f"All {len(raw)} signs" in c["detail"]
        assert re.search(fr"(?:uses |is |minimum of ){actual}\b",msg)
        assert re.search(fr"\b{value} (?:distinct ways|possible segmentations|ways\.)",msg)


def calculations(data, oracle):
    totals=Counter()
    rows=set()
    profiles=set()
    for run in data["runs"]:
        assert len(run["attempts"])==5
        pp={oracle._INPUTS[a["id"]][0] for a in run["attempts"]}
        assert len(pp)==1
        pk=pp.pop()
        assert pk not in profiles
        profiles.add(pk)
        p=oracle._PROFILES[pk]
        field_title(p,run["objective"])
        for a in run["attempts"]:
            aid,cert=a["id"],a["certificate"]
            assert type(cert) is int
            _,mark,choice,orig,upd=oracle._INPUTS[aid]
            assert (p,mark) not in rows
            rows.add((p,mark))
            assert ("updated" in a) == (upd is not None)
            for name,values in (("check",orig),("updated",upd)):
                if values is None:
                    continue
                raw=branch(p,choice,values)
                c=a[name]
                compare_fact(p,mark,choice,raw,cert,c,True)
                assert oracle.verdict(aid,cert,name=="updated")==c
                totals["checked"]+=1
                if name=="updated":
                    assert run["share"] and a["check"]["status"]!="unresolved" and orig!=upd
                    if p[0]!="lattice":
                        assert sum(x!=y for x,y in zip(orig[0],upd[0],strict=True))==1
                    totals["withdrawal" if c["status"]=="unresolved" else "correction"]+=1
        totals["shared" if run["share"] else "private"]+=1
    assert totals==Counter(checked=108,withdrawal=4,correction=4,shared=16,private=4)
    assert profiles==set(oracle._PROFILES)
    return dict(totals)
