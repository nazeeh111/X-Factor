"""Construct competing finite models and check each claimed evidence dependency."""
import resource
import runpy
import sys
import time
from collections import Counter
from fractions import Fraction as F
from math import gcd, lcm

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__):
    raise SystemExit("Use python3 -IBS")
cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
resource.setrlimit(resource.RLIMIT_CPU, (30 if cap == resource.RLIM_INFINITY else min(30, cap), cap))

f = runpy.run_path("finite.py")
e = f["e"]
tables,layout,facts = f["tables"],f["layout"],f["facts"]
slot,public,failed = f["slot"],f["public"],f["failed"]
fixed,moments,music,press = f["fixed"],f["moments"],f["music"],f["press"]
rid,qid = f["rid"],f["qid"]
answers = e["solve"](facts)

def kernel(matrix,n):
    # Eliminate the constraint rows over Q. A primitive integer vector for
    # each nonpivot coordinate spans the corresponding rational nullspace.
    a = [[F(x) for x in row] for row in matrix]
    pivots = []
    for j in range(n):
        p = len(pivots)
        found = next((i for i in range(p,len(a)) if a[i][j]),None)
        if found is None:
            continue
        a[p],a[found] = a[found],a[p]
        a[p] = [v/a[p][j] for v in a[p]]
        for i in range(len(a)):
            if i!=p:
                a[i] = [x-a[i][j]*y for x,y in zip(a[i],a[p])]
        pivots.append(j)
    for j in range(n):
        if j in pivots:
            continue
        delta = [F(i==j) for i in range(n)]
        for p,h in enumerate(pivots):
            delta[h] = -a[p][j]
        scale = lcm(*(x.denominator for x in delta))
        integers = [int(scale*x) for x in delta]
        step = gcd(*integers)
        v = [x//step for x in integers]
        assert all(sum(b*c for b,c in zip(row,v))==0 for row in matrix)
        yield v

def perturb_linear(k,omit=None):
    data = tables[k]
    if k.startswith("m"):
        old = [dict(data).get(n,0) for n in range(1,21)]
        def from_counts(xs):
            return tuple((j,c) for j,c in enumerate(xs,1) if c)
    else:
        old = list(data[1])
        def from_counts(xs):
            return data[0],tuple(xs)
    n = len(old)
    matrix = []
    for metric,index in slot.get(k,{}).items():
        if index==omit:
            continue
        # A failed check constrains only the observed audit coordinate.
        if k[0]=="m":
            exponent = layout[index][2] if index in failed else metric
            matrix.append([d if exponent%d==0 else 0 for d in range(1,n+1)])
        else:
            row = []
            for j in range(n):
                if index in failed:
                    row.append(int(j==layout[index][2]))
                else:
                    row.append(moments(data[0],[int(i==j) for i in range(n)])[metric])
            matrix.append(row)
    # A coordinate basis in natural order can miss a feasible direction under
    # nonnegativity. In particular the warp F(2) variation must also preserve
    # the F(10) diagnostic. Pivot on measured exponents first for the
    # single-record challenge. For an unobserved period y prioritize the
    # divisors of y. This couples changes at periods 1, 2, 5 and 10 in Orris.
    priority = set()
    if k[0]=="m" and omit is not None:
        priority = {layout[i][2]-1 if i in failed else t-1 for t,i in slot.get(k,{}).items()}
    elif k[0]=="m":
        exponent = {"mk":12,"ml":4,"mo":10,"mw":9}[k]
        priority = {d-1 for d in range(1,exponent+1) if exponent%d==0}
    order = sorted(range(n),key=lambda j:j not in priority)
    permuted = [[row[j] for j in order] for row in matrix]
    for vector in kernel(permuted,n):
        direction = [vector[order.index(j)] for j in range(n)]
        for sign in (1,-1):
            xs = [c+sign*d for c,d in zip(old,direction)]
            if min(xs)<0 or (k=="pa" and xs[0]<4):
                continue
            if k=="mo" and xs[9]<2:
                continue
            model = from_counts(xs)
            if omit in failed and fixed(model,layout[omit][2])==layout[omit][3]:
                continue
            yield model

def log_with(k,edit=None,delta=1,spread=False):
    # Construct a new trace instead of modifying the original jobs. Put all
    # positive waits just after job one. Reserve slack for the last job.
    summary = press(tables[k])[0]
    if k=="el":
        summary["I"] = 4
    s1 = 3 if k=="ec" else 5
    if edit=="service":
        s1 += delta
    elif edit is not None:
        summary[edit] += delta
    n,p,w,i,t = [summary[x] for x in "NPWIT"]
    d = n-i
    q,r = divmod(w,d)
    waits = [0]+[q+1]*r+[q]*(d-r)+[0]*(i-1)
    assert 1<=q and max(waits)<=s1 and i>=2 and p<t
    services = [s1]+[1]*(n-1)
    if spread:
        for j in range(1,n-1):
            services[j] = max(1,waits[j+1])
    services[-1] += p-sum(services)
    starts = [sum(services[:j]) for j in range(n)]
    starts[-1] += t-p
    jobs = tuple((a-b,s) for a,b,s in zip(starts,waits,services))
    assert press(jobs)[0]==summary
    return jobs

def another_reading(k,t):
    base,(a,b,c) = tables[k]
    versions = list(c[0])
    versions[t-base] += 1
    return base,(a,b,(tuple(versions),))

def candidates(index):
    k,t,_,_ = layout[index]
    if k[0] in "mp":
        yield from perturb_linear(k,index)
    elif k[0]=="e":
        yield log_with(k,"service" if index in failed else t)
    else:
        yield another_reading(k,t)

def compare(k,data):
    fresh = {**facts,**public(k,data)}
    return fresh,{r for r in fresh if fresh[r]!=facts[r]}

def dependency_check():
    necessary = {}
    for q,pair in answers.items():
        for ref in pair["targets"]:
            necessary.setdefault(int(ref[1:]),[]).append(q)
    examples = {}
    for index,users in sorted(necessary.items()):
        k = layout[index][0]
        for alternative in candidates(index):
            changed,which = compare(k,alternative)
            if not which:
                continue
            assert which=={index}
            recomputed = e["solve"](changed)
            effects = {q:p["answer"] for q,p in recomputed.items() if p!=answers[q]}
            if set(effects)==set(users):
                examples[rid(index)] = dict(setting=k,table=alternative,baseline=facts[index],
                                            alternate=changed[index],affected=effects)
                break
        else:
            raise AssertionError(("no witness",rid(index),k,users))
    n = sum(len(x["affected"]) for x in examples.values())
    print(len(examples),"one-record variations,",n,"necessary reference occurrences")
    assert len(examples)==63 and n==96
    return examples

def queue_peak(jobs):
    counts,starts,_ = press(jobs)
    return max(sum(r<=t<a for (r,s),a in zip(jobs,starts)) for t in range(counts["T"]))

def gaps():
    specifications = {
        1:("pa",lambda d:F(d[1][2],moments(*d)["Z"])),
        5:("vd",lambda d:sum(music(d)[j]*music(d)[18-j] for j in (8,9,10))),
        10:("vn",lambda d:music(d)[9]),
        12:("ph",lambda d:F(moments(*d)["E"],moments(*d)["Z"])),
        14:("el",lambda d:F(press(d)[0]["W"],len(d)-press(d)[0]["I"])),
        16:("vb",lambda d:F(music(d)[11],music(d)[10]+music(d)[11])),
        24:("vs",lambda d:2*music(d)[10]*music(d)[11]),
        37:("pc",lambda d:F(moments(*d)["K"],moments(*d)["Z"])),
        38:("mk",lambda d:fixed(d,12)),
        41:("ml",lambda d:fixed(d,4)),
        49:("et",queue_peak),
        50:("ec",lambda d:press(d)[0]["W"]),
        53:("ep",lambda d:press(d)[0]["P"]),
        58:("mo",lambda d:10*dict(d).get(10,0)),
        63:("pf",lambda d:moments(*d)["Z"]),
        64:("mw",lambda d:9*dict(d).get(9,0))
    }
    alternates = {5:[another_reading("vd",10)],10:[another_reading("vn",9)],
                  14:[log_with("el","I",d) for d in (0,-1)],
                  16:[another_reading("vb",11)],24:[another_reading("vs",11)],
                  49:[log_with("et",spread=x) for x in (False,True)],
                  50:[log_with("ec","W")],53:[log_with("ep","P")]}
    assert {qid(q) for q in specifications}=={k for k,v in answers.items() if v["answer"] is None}
    examples = {}
    for q,(k,fn) in specifications.items():
        baseline = fn(tables[k])
        for alt in alternates[q] if q in alternates else perturb_linear(k):
            fresh,which = compare(k,alt)
            assert not which and fresh==facts
            after = fn(alt)
            if baseline!=after:
                examples[qid(q)] = dict(setting=k,table=alt,baseline=str(baseline),alternate=str(after))
                print(qid(q),k,"same public evidence",baseline,"versus",after)
                break
        else:
            raise AssertionError(("gap unresolved",qid(q),k))
    return examples

if __name__=="__main__":
    e["save"]("witnesses.json",{"necessity":dependency_check(),"gaps":gaps()})
    print("Process CPU through countermodels",f"{time.process_time():.6f}")
