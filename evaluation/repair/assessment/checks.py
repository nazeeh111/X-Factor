"""Read-only checks for the sealed correction study. Run python3 -IBS checks.py."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from itertools import combinations, product
from math import ceil
from time import process_time
from types import SimpleNamespace
from collections import Counter
from bisect import bisect_left, bisect_right
from copy import deepcopy
import ast, hashlib, json, runpy, sys, time

start = process_time()
assert __debug__, "Use ordinary assertions"
B = Path(__file__).resolve().parents[2] / "bench"
P = B / "evaluation/repair"
for folder, seal in (("cases","author.sha256"), ("replication","reader.sha256")):
    f = P / folder
    manifest = (f / "SHA256SUMS").read_bytes()
    assert (P / seal).read_text() == sha256(manifest).hexdigest() + "  " + folder + "/SHA256SUMS\n"
    for line in manifest.decode().splitlines():
        h, name = line.split("  ")
        assert sha256((f / name).read_bytes()).hexdigest() == h
data = json.loads((P / "cases/inputs.json").read_bytes())
keys = json.loads((P / "cases/answers.json").read_bytes())
assert keys == json.loads((P / "replication/results.json").read_bytes())
author, reader = [runpy.run_path(str(P / file))["answer"]
                  for file in ("cases/compute.py", "replication/independent.py")]
ver = SimpleNamespace(**runpy.run_path(str(P / "verify.py")))

def packing(g):
    # Physical footprints. Any set with at least five centres has a rooted five-subset.
    layers = [g[k]["offsets"] for k in ("amber", "blue", "copper")]
    fp = [{(j, (x+d)%36) for j, layer in enumerate(layers) for d in layer} for x in range(36)]
    pool = [x for x in range(1,36) if fp[x].isdisjoint(fp[0])]
    def rooted(k):
        return [(0,)+v for v in combinations(pool,k-1)
                if all(fp[x].isdisjoint(fp[y]) for x,y in combinations(v,2))]
    assert not rooted(5)
    sets = rooted(4)
    labelled = {tuple(sorted((x+j)%36 for x in v)) for v in sets for j in range(36)}
    scores = {}
    for v in sets:
        gaps = tuple(b-a for a,b in zip(v,v[1:]+(36,)))
        shape = min(w[i:]+w[:i] for w in (gaps,gaps[::-1]) for i in range(4))
        hits = sum(min(b-a,36+a-b) in g["focus"]["favoured"] for a,b in combinations(v,2))
        scores[shape] = hits,-max(gaps)
    top = max(scores.values())
    return dict(g6a=4, r9x=len(labelled), p0f=len(scores), w8m=top[0], t3z=-top[1],
                n7s=sum(v == top for v in scores.values()))

def heating(g):
    # Dense word set, filtered by the exact superposition of earlier heat pulses.
    def fit(k,a,b):
        def rank(i):
            r = [abs(x*i-y) for x,y in g[k]["observations"]]
            return max(r),sum(r),i
        return min(range(a,b+1), key=rank)
    C,G = fit("calorimeter",35,75),fit("plateau",3,10)
    h,p = g["heater"],g["protocol"]
    draw = Fraction(h["millivolts"]*h["milliamps"],1000)
    heat = draw*h["permille"]/1000
    assert heat.denominator == draw.denominator == 1
    n = p["active"]
    words = {w:0 for w in range(1<<n)}
    for c,l in product((C,C+1,C-1),(G,G+1,G-1)):
        D = c+2*l
        for t in range(1,n+p["passive"]+1):
            impulse = [(1<<i, 2*int(heat)*c**(t-1-i)*D**i) for i in range(min(t,n))]
            low = max(p["samplemin"] if t==p["sample"] else 0,
                      p["viewmin"] if p["viewfirst"]<=t<=p["viewlast"] else 0)
            high = min(p["peak"],p["endmax"]) if t==n+p["passive"] else p["peak"]
            for w in list(words):
                u = sum(q for bit,q in impulse if w & bit)
                if not (low*D**t <= u <= high*D**t):
                    del words[w]
                elif t == n+p["passive"]:
                    words[w] = max(words[w],Fraction(u,D**t))
        if (c,l)==(C,G):
            nominal = len(words)
    count = min(w.bit_count() for w in words)
    best = [v for w,v in words.items() if w.bit_count()==count]
    return dict(r2n=C, j6t=G, u6s=nominal, c0f=len(words), l3p=count, p7e=len(best), a5j=2*count*int(draw),
                h8k=ceil(1000*min(best)))

def gears(g):
    # Direct tangency, integer turn search, exact endpoint speeds.
    x,s,p = g["counter"],g["printstock"],g["plate"]
    m = Fraction((x["rollovers"]*1024+x["closes"]-x["opens"])*60000,x["marks"]*x["gatems"])
    t = Fraction(s["pitchmm"]*s["permin"]*s["turns"],s["travelmm"])
    sq = sum((u-v)**2 for u,v in zip(p["main"],p["counter"]))
    pairs = [(a,b) for a,b in combinations(sorted(g["rack"]["teeth"]),2)
             if ((a+b)*p["moduleum"])**2==4*sq]
    ranked = []
    for (a,b),(c,d) in product(pairs,repeat=2):
        if len({a,b,c,d})<4:
            continue
        for r in range(1,116):
            if (r*d)%c == (r*b*d)%(a*c) == 0:
                limit = ceil(10**6*max(abs((m+i)*a*c/(b*d*t)-1) for i in (-9,9)))
                ranked.append((limit,r))
                break
    limit,r = min(ranked)
    return dict(l9d=len(ranked), v4z=sum(v<=25000 for v,_ in ranked), a1t=limit, d8c=r)

# Extract only the pinned functions. Optional integrations and subprocesses stay out.
from io import BytesIO
from pathlib import PurePosixPath
memory = {}
class Input(PurePosixPath):
    def resolve(self):
        return self
    def is_file(self):
        return self in memory
    def open(self,mode):
        assert mode=="rb"
        return BytesIO(memory[self])
def subset(file,names,**extra):
    tree = ast.parse(file.read_bytes())
    env = dict(globals(), **extra)
    tree.body = [f for f in tree.body if isinstance(f,(ast.FunctionDef,ast.ClassDef))
                 and (not names or f.name in names.split())]
    exec(compile(tree,file.name,"exec"),env)
    return SimpleNamespace(**{f.name:env[f.name] for f in tree.body})

exp = subset(P/"experiment.py","observations encoded require extract confirm", verify=ver)
ground = subset(P/"controls.py","ground").ground
lineage = subset(B/"integrations/lineage.py","",
                 user_context=SimpleNamespace(affects=lambda *a:False),
                 attribution=SimpleNamespace(assessments=lambda s:{}, for_finding=lambda *a,**k:None))
def invoke(s,kind,packet):
    assert kind == "verifier"
    return ver.verify(packet,s["model"],s["groups"].__getitem__,reader)

def recheck(root,s,i,reply):
    result = core.verify(s,reply)
    s.setdefault("rechecks",[]).append(dict(attempt=i,revision=0,check=result))

core = subset(B/"xfactor.py",
              "attempt_checks verification_root current_inputs evidence_snapshot verify UnavailableInput scientific_fields",
              Path=Input, STATUSES={"partial","unresolved"}, checked_metric=lambda c:None, research_check=lambda c:c)
core.checked_metric = lambda c:None
core.has_checkpoint = core.honour_cancellation = lambda *a:False
core.recheck_attempt = recheck
sys.modules["xfactor"] = core  # local fixture for lineage's internal imports

def write_evidence(folder,groups):
    for k,g in groups.items():
        memory[folder/"observations"/(k+".json")]=exp.encoded(g)

def make_state(folder,field,case):
    model = dict(field=field,objective=case["objective"],nodes=case["nodes"])
    common = ["brief.md","verify.py","independent.py","graph.json"]
    for name in ("cases/brief.md","verify.py","replication/independent.py"):
        memory[folder/Path(name).name]=(P/name).read_bytes()
    memory[folder/"graph.json"]=exp.encoded(model)
    groups = case["original"]
    write_evidence(folder,groups)
    paths = {k:["observations/"+k+".json"] for k in groups}
    paths["_definition"] = ["graph.json"]
    cfg = dict(verifier=True,evidence_files=common,evidence_groups=paths)
    return dict(model=model,objective=model["objective"],cwd=str(folder),history=[],
                groups=groups,config=cfg,steps=80)

def fill(s,values):
    field,nodes = s["model"]["field"],s["model"]["nodes"]
    _,links = exp.extract(lineage.trace(s),field,nodes)
    for n in nodes:
        k=n["id"]
        if k in links:
            continue
        i = len(s["history"])+1
        cert = dict(node=k,value=values[k],evidence_group=n["group"] or "_definition")
        reply = dict(request_id=str(i),certificate=cert,claim=ver.statement(field,n,values[k]))
        if n["parents"]:
            reply["depends_on"] = [links[p] for p in n["parents"]]
        checked=core.verify(s,reply)
        assert checked["status"]=="partial"
        s["history"].append(dict(response=reply,check=checked))
        links[k]=i

def inspect_views(s,changed):
    rows = lineage.trace(s)["findings"]
    brief = lineage.impact(s)
    states,groups,invalid = ground(s["model"]["nodes"],changed)
    assert {r["attempt"]:r["state"] for r in rows} == states
    assert {r["attempt"]:r["changed_inputs"] for r in brief["noncurrent"] if r.get("changed_inputs")} == groups
    assert {r["attempt"]:sorted(r["invalidated_by"]) for r in brief["noncurrent"] if r.get("invalidated_by")} == invalid
    tagged,missing = set(),set()
    for r in rows:
        for name,h in r["evidence_sha256"].items():
            if name in r.get("changed_inputs",[]):
                tagged.add((name,h))
            if r.get("reason","").startswith("missing or out-of-directory verification input: "+name+" "):
                missing.add((name,h))
    def join(pins):
        return {r["attempt"]:sorted(name for name,h in r["evidence_sha256"].items() if (name,h) in pins)
                for r in rows if pins.intersection(r["evidence_sha256"].items())}
    assert join(tagged|missing) == groups
    assert not join({(name,"0"*64) for name,h in tagged|missing})
    assert not join({("other",h) for name,h in tagged|missing})
    print("  direct, inline, joined, joined with reason",len(groups),sum(bool(r.get("changed_inputs")) for r in rows),
          len(join(tagged)),len(join(tagged|missing)))
    return brief

def missing_event(event):
    # Run exactly the assertions and saved fields of the missing-input branch.
    tree = ast.parse((P/"controls.py").read_bytes())
    sequence = next(t for t in tree.body if isinstance(t,ast.FunctionDef) and t.name=="sequence")
    branch = next(t for t in ast.walk(sequence) if isinstance(t,ast.If)
                  and isinstance(t.test,ast.Name) and t.test.id=="missing")
    assert isinstance(branch.body[-1],ast.Continue)
    tree.body = branch.body[:-1]
    env = dict(require=exp.require,code="missing",current=event,events=[])
    exec(compile(tree,"controls.py","exec"),env)
    return env["events"][0]

def probes(folder,field,case,key,target,root):
    s=make_state(folder,field,case)
    fill(s,key["00"])
    original=deepcopy(s["history"])
    current=exp.observations(case,"11")
    s["groups"]=current
    write_evidence(folder,current)
    a,b = (r["group"] for r in case["revisions"])
    joint=inspect_views(s,{a,b})
    # The pure checker takes supplied verdicts on trust. The engine binds them.
    old = original[target-1]["response"]
    premises = lineage.premises(s,map(str,old["depends_on"]))
    packet = dict(objective=s["objective"],response=old,premises=premises)
    assert ver.verify(packet,s["model"],current.__getitem__,reader)["status"]=="partial"
    assert key["00"][old["certificate"]["node"]] != key["11"][old["certificate"]["node"]]
    try:
        core.verify(s,old)
    except ValueError as e:
        assert "stale evidence" in str(e)
    else:
        raise AssertionError("Engine accepted stale support")
    # The path-only compact view loses the cause. Retesting separates the outcomes.
    del memory[folder/"observations"/(a+".json")]
    def wire(view):
        return (json.dumps(view,ensure_ascii=False,indent=2)+"\n").encode()
    assert wire(inspect_views(s,{a,b})) == wire(joint)
    missing=deepcopy(s)
    event=lineage.retest(None,missing,fresh=False)
    statuses=Counter(r["state"] for r in event["findings"])
    assert event["rechecked"] == [4,5]
    assert [r["check"]["status"] for r in missing["rechecks"]] == ["partial","unresolved"]
    # Change the surviving identity without changing any saved event field.
    fault=deepcopy(event)
    left,right=fault["findings"][3:5]
    assert (left["attempt"],right["attempt"])==(4,5)
    assert (left["state"],right["state"])==("current","unresolved")
    for attr in ("state","status"):
        left[attr],right[attr]=right[attr],left[attr]
    assert missing_event(event) == missing_event(fault)
    print("  missing",event["unavailable"],event["rechecked"],dict(statuses))
    for intermediate in ("10","01"):
        seq=deepcopy(s)
        for version in (intermediate,"11"):
            seq["groups"]=exp.observations(case,version)
            write_evidence(folder,seq["groups"])
            lineage.retest(None,seq,fresh=False)
            fill(seq,key[version])
            assert exp.extract(lineage.trace(seq),field,case["nodes"])[0] == key[version]
            assert seq["history"][:len(original)] == original
    write_evidence(folder,current)
    for title,state,force in (("restored",missing,False),("selective",deepcopy(s),False),("all",s,True)):
        row=lineage.retest(None,state,fresh=force)
        if title!="restored":
            assert sum(c["check"]["status"]=="unresolved" for c in state["rechecks"])==2
        before=len(state["history"])
        fill(state,key["11"])
        final=lineage.trace(state)
        def score():
            return exp.confirm(SimpleNamespace(call=lambda _:final),field,case["nodes"],key["11"])
        digest=score()
        assert state["history"][:before] == original
        print(" ",title,row["rechecked"],"new",len(state["history"])-before)
        if title=="selective":
            # Counterfactual faulty trace only. Exercise the scoring predicate in isolation.
            stale=final["findings"][root-1]
            assert stale["state"]=="current"
            pins=stale["evidence_sha256"]
            stale["evidence_sha256"]=original[root-1]["check"]["evidence_sha256"]
            assert pins != stale["evidence_sha256"] and score() == digest
            stale["evidence_sha256"]=pins
            linked=next(r for r in final["findings"] if r["state"]=="current" and r.get("dependency_sha256"))
            linked["dependency_sha256"]={k:"0"*64 for k in linked["dependency_sha256"]}
            assert score()==digest
            n=case["nodes"][root-1]
            stale["statement"]=ver.statement(field,n,key["11"][n["id"]]+1)
            try:
                score()
            except ValueError:
                pass
            else:
                raise AssertionError("Wrong number passed")

for field,check,target,root in (("math",packing,10,1),("science",heating,15,4),("engineering",gears,19,1)):
    case,key=data[field],keys[field]
    print(field)
    for version in ("00","10","01","11"):
        g=exp.observations(case,version)
        for fn in (author,reader):
            result={}
            for n in case["nodes"]:
                p={k:result[k] for k in n["parents"]}
                result[n["id"]]=fn(field,n["id"],g.get(n["group"]),p)
            assert result==key[version] and all(type(x) is int for x in result.values())
        audit=check(g)
        assert audit.items() <= key[version].items()
        print(" ",version,audit)
    memory.clear()
    probes(Input("."),field,case,key,target,root)
print("PASS. Check process CPU seconds",round(process_time()-start,3))
