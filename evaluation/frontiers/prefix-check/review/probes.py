"""Small, independent input generators. Run from this folder with python3 -B -S probes.py."""
import hashlib
import json
import resource
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CPU, (30, 35))
assert __debug__, "run without -O"
out = Path(__file__).resolve().parent
project = out.parents[3]
root = project / "evaluation/frontiers/prefix/review"
files = json.loads((out / "manifest.txt").read_text())["files"]
for entry in files:
    path = project / entry["path"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"], path
print("Pinned inputs checked", len(files), "Python", sys.version.split()[0], flush=True)
sys.path.insert(0, str(root / "code"))
import complete as packet
import contact_control as matching


def ranges():
    # Infer the families and their allowable methods without the packet's audit routines.
    plan = json.loads((root / "jobs.json").read_text())
    families = {f"q7-{a}.bin": a for a in range(57,65)}
    families.update({f"m{a}-{e}.bin": a for a in (55,56) for e in range(99-a,a)})
    assert len({j["name"] for j in plan}) == len(plan)
    assert set(j["file"] for j in plan) == set(families)
    tally = Counter()
    for fname,a in families.items():
        pos = 0
        group = sorted((j for j in plan if j["file"] == fname), key=lambda j:j["start"])
        for j in group:
            m = j["solver"]
            assert m in ("direct1","direct3","fastrow")
            assert m != "fastrow" or (a in (55,56) and int(fname[4:-4]) >= 48)
            assert j["order"] == a and j["start"] == pos <= j["stop"]
            assert j["stop"] > pos or (len(group) == 1 and pos == 0)
            tally[m] += j["stop"] - pos
            pos = j["stop"]
    print("Plan only, no receipts", len(plan), "ranges", len(families), "families", dict(tally), "sum", sum(tally.values()))


def scalar():
    # Enumerate component counts rather than edge counts. The other layer is nonempty
    # unless x=0, in which case a connected path on 221 sites violates premise 1.
    allowed = set()
    for x in range(1,25):
        for v in range(111,221):
            for p in range(3):
                if x % 2 != p % 2:
                    continue
                g = (x+p)//2
                if v >= 115 and g < v-101: continue
                if v in (113,114) and g < 14: continue
                if v == 112 and g <= 13 and 221-v > 108: continue
                allowed.add((v,x,p,g))
    assert {v for v,x,p,g in allowed} == {111}
    assert sorted((x,p) for v,x,p,g in allowed if g == 13) == [(24,2)]
    print("Outer cases",len(allowed),"by p",dict(sorted(Counter(p for _,_,p,_ in allowed).items())))
    splits = Counter()
    edge98 = set()
    for g in range(1,14):
        for t in range((111-g)//8+1):
            for left in range(56,65):
                for q in range(1,g+t):
                    r = g+t-q
                    if t > 2*min(q,r): continue
                    a,b,e,f = left,111-left,left-q,111-left-r
                    if left > 56:
                        assert b+2 <= a and f+2 < b+2 and 2*(f+2)+t <= 2*(b+2)
                        assert 100 <= e+f+2+t <= 112 and e+f+2 >= 7*t
                    else:
                        if e <= 42 or f > max(48,e):
                            a,b,e,f = b,a,f,e
                        assert e >= 99-a
                    cap = (42 if e<=48 else e-1) if a == 55 else (max(48,e) if a == 56 else b-1)
                    assert max(0,98-e-cap) <= t <= min(13,(e+cap)//7,2*(a-e))
                    assert f <= cap and e+f+t == 111-g
                    splits[a] += 1
                    if g==13: edge98.add((a,e,f,t))
    assert (55,44,42,12) in edge98
    print("Inner scalar cases",sum(splits.values()),"first orders",dict(sorted(splits.items())),"E98",len(edge98))
    for a in (55,56):
        vals = []
        for u in range((a-1)//7+1):
            for q in range(1,29):
                for r in range(1,a-27):
                    e,f = 28-q, a-28-r
                    if a == 56 and e < f: continue
                    if 2*min(q,r) < u or e+f < 6*u or e+f+u < 99-a: continue
                    vals.append(e)
        assert min(vals) >= (14 if a == 55 else 18)
        print("First Q6 size 28, corner order",a,"minimum edges under scalar tests",min(vals))


def members(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m -= b


def labels(n):
    return [{i ^ (1<<j) for j in range(n)} for i in range(1<<n)]


def describe(s,adj):
    S = set(members(s))
    deg = {x:len(S & adj[x]) for x in S}
    if max(deg.values(),default=0) > 2:
        return None
    comps = {}
    unseen = S.copy()
    while unseen:
        first = unseen.pop()
        todo = [first]
        edges = 0
        for x in todo:
            comps[x] = first
            edges += deg[x]
            new = adj[x] & unseen
            todo.extend(new)
            unseen -= new
        if edges != 2*(len(todo)-1):
            return None
    return S,comps,deg


def q5():
    # Generate every Q5 path directly, keeping one direction of traversal.
    # Compare placements for all nonempty Q4 forest first sides up to cube isometry.
    adj = labels(4)
    valid = {s for s in range(65536) if describe(s,adj) is not None}
    print("Q4 linear forests",len(valid),"maximum order",max(s.bit_count() for s in valid))
    valid.discard(0)
    reps = set()
    gens = [[1<<(x^(1<<i)) for x in range(16)] for i in range(4)]
    for i in range(3):
        gens.append([1<<(x ^ ((3<<i) if ((x>>i)&3) in (1,2) else 0)) for x in range(16)])
    while valid:
        root = min(valid)
        reps.add(root)
        valid.remove(root)
        orbit = [root]
        for x in orbit:
            for g in gens:
                y = sum(g[t] for t in members(x))
                if y in valid:
                    valid.remove(y)
                    orbit.append(y)
    adj5 = [sum(1<<p for p in row) for row in labels(5)]
    expected = {}
    totals = Counter()
    def grow(start,head,used,free,depth):
        s,t = used&65535,used>>16
        if start < head and not depth%2 and s and t:
            totals["paths"] += 1
            if s in reps:
                key = (s,t.bit_count(),start.bit_count()%2,int(start<16)+int(head<16),s&t)
                expected.setdefault(key,t)
        for v in members(free & adj5[head]):
            grow(start,v,used|(1<<v),free & ~adj5[head],depth+1)
    for v in range(32):
        grow(v,v,1<<v,((1<<32)-1)^(1<<v),0)
    stats = Counter()
    returned = set()
    for s in sorted(reps):
        S,ids,deg = describe(s,adj)
        for m in range(1,9):
            if (s.bit_count()+m)%2 == 0: continue
            trial = packet.Search(s,m,stats,False)
            for c,p,k in trial.endpoints():
                totals["queries"] += 1
                if not trial.setup(c,p,k): continue
                answer = trial.visit(k,(65535 ^ s) | k)
                if not answer: continue
                key = (s,m,c,p,k)
                assert key in expected, ("unexpected",key,answer)
                returned.add(key)
                totals["p"+str(p)] += 1
                totals["two_isolates"] += sum(v==0 for v in deg.values())==2
                totals["two_small"] += sum(v<=2 for v in Counter(ids.values()).values())==2
                real = s | (expected[key]<<16)
                widths = [sum((real >> (u^(1<<j))) & 1 for u in members(real))//2 for j in range(5)]
                least = widths[-1] == min(widths)
                totals["tied_least"] += least and widths.count(widths[-1])>1
                flag = matching.query(4,S,adj,ids,deg,m,c,p,set(members(k)),least)
                assert flag == "retained", (flag,key)
    assert set(expected)==returned, ("lost", list(set(expected)-returned)[:5])
    assert min(totals[k] for k in ("two_isolates","two_small","tied_least","p0","p1","p2"))
    print("Q5 even paths through bit 4, all other widths allowed",dict(totals))
    print("First-side orbit representatives",len(reps),"positive placements",len(expected),"missed or extra",0,"search stats",dict(stats),flush=True)


def q9():
    # Independent transcription from Orland et al. v3, Appendix E, first example.
    turns = ("012031450621065026314321035023"
             "621062360740632601263206483026"
             "315326312036234023620162360750"
             "632601263206523620134120132610"
             "215621026302106746012063201260"
             "481620135120132610214621026302"
             "10675601206")
    path = [0]
    for d in turns: path.append(path[-1]^(1<<int(d)))
    assert len(set(path)) == len(path) == 192
    assert all(((x^y).bit_count() == 1) == (j==i+1)
               for i,x in enumerate(path) for j,y in enumerate(path) if j>i)
    print("Verified induced Q9 witness",len(turns),"edges, widths",sorted(Counter(turns).values()))
    adj = labels(8)
    sample = {}
    # Each key gets the longest observed segment, in the indicated orientation.
    for i in range(0,54,3):
        for end in range(i+2,192,2):
            widths = [turns[i:end].count(str(j)) for j in range(9)]
            for j,x in enumerate(widths):
                if not 1<=x<=26: continue
                least = x == min(widths)
                tied = least and widths.count(x)>1
                for side in (0,1):
                    p = sum(((v>>j)&1) == side for v in (path[i],path[end]))
                    c = (path[i].bit_count() ^ side) & 1
                    terminal = int(turns[i]==str(j))+int(turns[end-1]==str(j))
                    key = (x,p,c,least,tied,terminal)
                    sample[key] = max(sample.get(key,()),(end-i,i,j,side))
    stats = Counter()
    bins = Counter()
    with (out/"path-cases.txt").open("w") as fh:
        for key,(length,i,j,side) in sorted(sample.items()):
            x,p,c,least,tied,terminal = key
            def project(v):
                return ((v % (1<<j)) | ((v>>(j+1))<<j))
            s,t = [sum(1<<project(v) for v in path[i:i+length+1] if ((v>>j)&1)==d) for d in (side,1-side)]
            k = s&t
            assert k.bit_count() == x
            S,ids,deg = describe(s,adj)
            assert x+p==2*len(set(ids.values()))
            assert sum(sz<=2 for sz in Counter(ids.values()).values()) <= p
            sign = lambda w: sum((-1)**(u.bit_count()%2) for u in members(w))
            assert 2*sign(s)==sign(k)+p*((-1)**c)
            assert 2*sign(t)==sign(k)-(2-p)*((-1)**c)
            trial = packet.Search(s,t.bit_count(),stats,least)
            assert (c,p,k) in trial.endpoints() and trial.setup(c,p,k)
            # Only fix the crossing sites. Permit up to eight other unrelated positions.
            extra = sum(1<<u for u in list(members(((1<<256)-1) ^ (s|t)))[::9][:8])
            answer = trial.visit(k,t|extra)
            assert answer and len(answer)==length+1 and len(set(answer))==length+1, key
            assert all(((u^v).bit_count()==1)==(b==a+1)
                       for a,u in enumerate(answer) for b,v in enumerate(answer) if a<b)
            flag = matching.query(8,S,adj,ids,deg,t.bit_count(),c,p,set(members(k)),least)
            assert flag == "retained", (flag,key)
            bins["minimum"] += least
            bins["tied_minimum"] += tied
            bins["x24_p2_nonminimum"] += x==24 and p==2 and not least
            bins["p"+str(p)] += 1
            for w in (s,t):
                for r in range(4):
                    print((w>>(r*64))&((1<<64)-1),end=" ",file=fh)
            print(p,file=fh)
    assert bins["minimum"] and bins["x24_p2_nonminimum"]
    print("Q9 positive queries",len(sample),dict(bins),"stats",dict(stats))


if __name__=="__main__":
    ranges()
    scalar()
    q5()
    q9()
    print("Python CPU seconds",round(time.process_time(),4))
