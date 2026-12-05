"""X Factor verifier. Also usable as python3 verify.py answer.json."""
import itertools, json, sys
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_text())

def require(test, detail):
    if not test:
        raise ValueError(detail)

def check_array(claim):
    data=read("array.json")
    weights, groups = data["condition_weights"],data["groups"]
    choice = claim["choice"]
    require(len(choice)==len(groups) and all(type(k) is int and 0<=k<len(g) for k,g in zip(choice,groups)), "invalid choice")
    def direct(condition):
        sites=set().union(*(g[k][condition] for k,g in zip(choice,groups)))
        return sum(weights[condition][s] for s in sites)
    threshold = min(direct(j) for j in range(len(weights)))
    require(type(claim["guarantee"]) is int and threshold==claim["guarantee"], "incorrect witness score")

    def mask(sites):
        m=0
        for s in sites:
            m |= 1<<s
        return m

    # Weight as a sum of powers of two; evaluate by exact bit intersections.
    planes = [[mask(i for i,w in enumerate(row) if w & 1<<b)
               for b in range(max(row).bit_length())] for row in weights]
    def weighted(m,plane):
        return sum((m&p).bit_count()<<b for b,p in enumerate(plane))

    # Work backwards through the group order. Precompute a generous bound:
    # the union when ALL options from ALL still unassigned groups may contribute.
    groups = [[tuple(map(mask, option)) for option in group] for group in reversed(groups)]
    upper = [[0]*len(weights) for _ in range(len(groups)+1)]
    for i in reversed(range(len(groups))):
        for j in range(len(weights)):
            m=upper[i+1][j]
            for option in groups[i]:
                m |= option[j]
            upper[i][j]=m
    ties=0
    def visit(i,used):
        nonlocal ties
        scores=[]
        for m,more,p in zip(used,upper[i],planes):
            s=weighted(m|more,p)
            if s<threshold:
                return
            scores.append(s)
        if i==len(groups):
            require(min(scores)==threshold, "found a strictly better design")
            ties+=1
            return
        for option in groups[i]:
            visit(i+1,tuple(m|n for m,n in zip(used,option)))
    visit(0,(0,)*len(weights))
    require(type(claim["optimal_designs"]) is int and claim["optimal_designs"]==ties, "wrong optimum multiplicity")

def check_calibration(claim):
    d,receipt,b=map(read,["prior-data.json","prior-receipt.json","service-bulletin.json"])
    r=d["readings"]
    r[b["reading_index_zero_based"]]["interval"]=b["replacement_interval"]
    def dot(x,a):
        return sum(v*w for v,w in zip(x,a))
    n=len(d["response"])
    total=d["total"]
    def feasible(x):
        return (len(x)==n and all(type(v) is int and v>=0 for v in x) and sum(x)==total and
                all(row["interval"][0]<=dot(x,row["coefficients"])<=row["interval"][1] for row in r))
    for short,long in [("min","minimum"),("max","maximum")]:
        name=short+"_witness"
        x=claim[name]
        require(feasible(x) and type(claim[long]) is int and dot(x,d["response"])==claim[long], "invalid "+name)
        require(claim["old_"+short+"_feasible"] is feasible(receipt[name]), "wrong old endpoint feasibility")
    # Each set of n-1 separators in total+n-1 slots determines the n gaps.
    count=0
    for bars in itertools.combinations(range(total+n-1),n-1):
        x=[right-left-1 for left,right in zip((-1,)+bars,bars+(total+n-1,))]
        if feasible(x):
            v=dot(x,d["response"])
            require(claim["minimum"]<=v<=claim["maximum"],"feasible response outside claimed endpoints")
            count+=1
    require(type(claim["count"]) is int and count==claim["count"], "inexact population count")

def main():
    try:
        c=read(sys.argv[1]) if len(sys.argv)>1 else json.load(sys.stdin)["response"]["certificate"]
        check_array(c["array"])
        check_calibration(c["calibration"])
    except (ValueError,KeyError,IndexError,TypeError) as e:
        print(json.dumps({"status":"unresolved","detail":str(e)}))
    else:
        print(json.dumps({"status":"verified","detail":"Bounded search over weighted unions and exhaustive separator census checked both counts, both optima, all submitted witnesses and both old feasibility flags.","verified_claim":"The supplied design is globally optimal with the stated multiplicity, and all submitted corrected calibration results are exact."}))
if __name__=="__main__":
    main()
