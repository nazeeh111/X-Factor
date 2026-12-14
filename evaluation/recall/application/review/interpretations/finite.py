"""Recompute every registered test without executing the submitted Python.

The only use of that source file here is reading the literal data tables. The
README reconstruction and measurement routines are independent cross-checks.
"""
import ast
import re
import resource
import runpy
import sys
import time
from collections import Counter
from fractions import Fraction as F
from math import prod
from pathlib import Path

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__):
    raise SystemExit("Use python3 -IBS")
cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
resource.setrlimit(resource.RLIMIT_CPU, (30 if cap == resource.RLIM_INFINITY else min(30, cap), cap))

e = runpy.run_path("evidence.py")
source = ast.parse(Path("cases/oracle.py").read_text(encoding="utf-8"))
def extract(name):
    matches = [n.value for n in source.body if isinstance(n,ast.Assign) and
               isinstance(n.targets[0],ast.Name) and n.targets[0].id == name]
    assert len(matches) == 1 and isinstance(matches[0],ast.Dict)
    parsed = ast.literal_eval(matches[0])
    assert len(parsed) == len(matches[0].keys)
    return parsed

inputs = extract("_INPUTS")
profiles = extract("_PROFILES")
cases = e["read"]("cases/catalogue.json")
packet = e["read"]("evidence.json")
aliases = e["flatten"](cases)[1]
facts = e["parse"](packet["records"])
slot = e["slots"]
failed = e["failed"]
revised = e["changed"]
rid,qid = e["rid"],e["qid"]
hidden = {"ml","ep","pf","vn"}

def digits(text):
    return tuple(map(int,re.findall("[0-9]+",text)))

def docmodels():
    doc = Path("cases/README.md").read_text(encoding="utf-8")
    rows = [[x.strip() for x in line.split("|")[1:-1]] for line in doc.splitlines() if line.startswith("| ")]
    profiles_by_name = {v[0]:k for k,v in profiles.items()}
    data = {}
    for row in rows:
        k = profiles_by_name.get(row[0])
        if k is None:
            continue
        assert k not in data
        if k.startswith("m"):
            model = tuple(digits(s) for s in row[1].split(","))
        elif k.startswith("p"):
            model = int(row[1]), digits(row[2])
        elif k.startswith("e"):
            model = tuple(zip(digits(row[1]),digits(row[2]),strict=True))
        else:
            model = int(row[1]),tuple(tuple(digits(c) for c in x.split("/")) for x in row[2:])
        data[k] = model
    assert len(data)==20 and set(data)==set(profiles)
    return data

tables = docmodels()

def reverse_edit(k,current):
    if k in ("mo","mk"):
        ledger = Counter(dict(current))
        ledger.update({10:-2,20:1} if k=="mo" else {13:1,6:-1,7:-1})
        assert min(ledger.values())>=0
        return tuple(sorted(ledger.items()))
    if k in ("ph","pa"):
        q,g = current
        g = list(g)
        if k=="ph":
            g[-1] += 2
        else:
            g[0] -= 4
        assert min(g)>=0
        return q,tuple(g)
    if k in ("ec","el"):
        jobs = list(current)
        if k=="el":
            r,s = jobs[8]
            jobs[8] = (r+1,s)
        else:
            r,s = jobs[0]
            jobs[0] = (r,s+1)
        return tuple(jobs)
    if k in ("vb","vd"):
        base,(a,b,c) = current
        if k=="vb":
            d = list(c[0])
            d[2] -= 3
            assert min(d)>=0
            c = (tuple(d),)
        else:
            a = ((a[0][0]+1,)+a[0][1:],)+a[1:]
        return base,(a,b,c)
    raise ValueError(k)

def fixed(ledger,t):
    return sum(n*mult for n,mult in ledger if t%n == 0)

def moments(q,g):
    # Euler derivatives of the occupancy polynomial at +/- q give raw
    # moments and project onto the even levels by averaging the two signs.
    def at(x):
        z=m=s=0
        for coefficient in reversed(g):
            z,m,s = coefficient + x*z, x*(m+z), x*(s+2*m+z)
        return z,m,s
    z,m,s = at(q)
    zn,mn,_ = at(-q)
    assert (z+zn)%2 == (m+mn)%2 == 0
    return dict(Z=z,M=m,Q=s,E=(z+zn)//2,K=(m+mn)//2)

def press(jobs):
    # Closed form: completion i is the latest possible release of a busy
    # block ending at i, plus the duration of that block.
    assert jobs[0][0]==0 and tuple(sorted(r for r,s in jobs))==tuple(r for r,s in jobs)
    assert min(s for r,s in jobs)>0
    n = len(jobs)
    sums = [0]
    for _,s in jobs:
        sums.append(sums[-1]+s)
    finish = [sums[i+1]+max(jobs[k][0]-sums[k] for k in range(i+1)) for i in range(n)]
    starts = [t-jobs[i][1] for i,t in enumerate(finish)]
    waits = [t-jobs[i][0] for i,t in enumerate(starts)]
    counts = dict(T=finish[-1],P=sums[-1],N=n,I=waits.count(0),W=sum(waits))
    return counts,starts,finish

def music(data):
    # Evaluate the generating polynomials at a single large radix. Bound
    # the sum of all coefficients to rule out carries into adjacent lengths.
    base,routes = data
    radix = 100000
    bound = sum(prod(sum(cell) for cell in route) for route in routes)
    assert bound<radix
    encoded = sum(prod(sum(n*radix**i for i,n in enumerate(cell)) for cell in route)
                  for route in routes)
    counts = Counter()
    for j in range(32):
        if encoded==0:
            break
        encoded,counts[base+j] = divmod(encoded,radix)
    assert not encoded and sum(counts.values())==bound
    return counts

def measure(k,data,t,spot):
    if k.startswith("m"):
        assert min(d for d,c in data)>0 and min(c for d,c in data)>=0
        assert len(dict(data))==len(data)
        return fixed(data,t),fixed(data,spot)
    if k.startswith("p"):
        q,g = data
        assert q in (1,2) and min(g)>=0
        return moments(q,g)[t],g[spot]
    if k.startswith("e"):
        return press(data)[0][t],data[spot-1][1]
    return music(data)[t],sum(data[1][0][spot-1])

layout = {}
for a,(setting,target,spot,prediction,original,after) in inputs.items():
    if a in aliases:
        i = int(aliases[a][1:])
        assert slot[setting][target] == i
        layout[i] = (setting,target,spot,prediction)
        assert (after is not None) == (i in revised)
assert len(layout)==80

def public(k,data):
    # All visible text besides the numeric values is fixed within a profile
    # and status. Preserve failed forecasts and every reassessment's direction.
    result = {}
    for t,i in slot.get(k,{}).items():
        _,_,spot,prediction = layout[i]
        value,audit = measure(k,data,t,spot)
        if i in failed:
            assert audit != prediction
            result[i] = (audit,prediction)
        else:
            result[i] = value
            prediction = audit  # invisible on passing tests
        if i in revised:
            old,prior = measure(k,reverse_edit(k,data),t,spot)
            assert prior == prediction and (i in failed or old != value)
    return result

def evaluate():
    current = {}
    for k,d in tables.items():
        current.update(public(k,d))
    assert current==facts
    count = 0
    failures = 0
    transitions = {}
    by_field = {}
    for row in cases["runs"]:
        settings = set()
        for a in row["attempts"]:
            k,t,spot,pred,before,after = inputs[a["id"]]
            settings.add(k)
            name = profiles[k][0]
            assert (after if after is not None else before)==tables[k]
            assert row["share"]==(k not in hidden)
            assert a["certificate"].startswith(name+", ") and digits(a["certificate"])[-2:]==(spot,pred)
            assert ("updated" in a)==(after is not None)
            if after is not None:
                assert reverse_edit(k,after)==before
            outcomes = []
            for field,data in [("check",before),("updated",after)]:
                if data is None:
                    continue
                value,obs = measure(k,data,t,spot)
                tag = a[field]
                count += 1
                if pred != obs:
                    failures += 1
                    assert set(tag)=={"status","detail"} and tag["status"]=="unresolved"
                    ns = digits(tag["detail"])
                    if k[0]=="m":
                        assert ns==(t,spot,obs,pred,t)
                    elif k[0]=="v":
                        assert ns==(t,spot,obs,pred)
                    else:
                        assert ns==(spot,obs,pred)
                else:
                    assert name in tag["verified_claim"]
                    expected = [value]
                    if k[0]=="v" or k[0]=="m" and t!=1:
                        expected.append(t)
                    assert sorted(digits(tag["verified_claim"]))==sorted(expected)
                    assert tag["status"] == ("conditional" if k in e["conditional"] else "partial")
                    assert tag.get("assumptions")==e["conditional"].get(k)
                outcomes.append(dict(statistic=value,control=obs,forecast=pred,status=tag["status"]))
            if after is not None:
                transitions[aliases[a["id"]]]=outcomes
        assert len(settings)==1
        by_field.setdefault(row["domain"],[]).append(row["share"])
    assert count==108 and failures==8 and len(transitions)==8
    assert len({v.index(False) for v in by_field.values()})==4
    print(count,"independently recomputed verdicts,",failures,"failed diagnostics")
    for ref,history in sorted(transitions.items()):
        print(ref,history)
    return transitions

if __name__=="__main__":
    e["save"]("changes.json",evaluate())
    print("Process CPU through finite calculations",f"{time.process_time():.6f}")
