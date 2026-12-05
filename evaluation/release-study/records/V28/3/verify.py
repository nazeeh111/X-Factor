"""Independent checker. Reads X Factor envelope on stdin and emits a verdict."""
import json
import sys
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text())


def check(ok, message):
    if not ok:
        raise ValueError(message)


def array_verify(c):
    data = read("array.json")
    sets = data["groups"]
    weights = data["condition_weights"]
    choice, target, ties = c["choice"], c["guarantee"], c["optimal_designs"]
    check(len(choice)==len(sets) and all(type(o) is int and 0<=o<len(g)
          for g,o in zip(sets,choice)), "choice is outside the design space")
    scores = []
    for k,row in enumerate(weights):
        sites = set().union(*(g[o][k] for g,o in zip(sets,choice)))
        scores.append(sum(row[s] for s in sites))
    check(min(scores)==target, "submitted design has a different guarantee")
    masks = [[[sum(1<<s for s in set(sites)) for sites in opt] for opt in group] for group in sets]
    layers = [[sum(1<<s for s,weight in enumerate(row) if (weight>>b)&1)
               for b in range(max(row).bit_length())] for row in weights]
    def score(mask,k):
        return sum((mask & layer).bit_count()<<b for b,layer in enumerate(layers[k]))
    n = len(sets)
    future = [[0]*3 for _ in range(n+1)]
    for g in reversed(range(n)):
        for k in range(3):
            future[g][k] = future[g+1][k]
            for opt in masks[g]:
                future[g][k] |= opt[k]
    def visit(g, current):
        limits = [score(current[k]|future[g][k],k) for k in range(3)]
        upper = min(limits)
        if upper < target:
            return 0
        if g == n:
            check(upper==target, "a design improves the asserted global maximum")
            return 1
        return sum(visit(g+1,tuple(x|y for x,y in zip(current,opt))) for opt in masks[g])
    count = visit(0,(0,0,0))
    check(count==ties, "different number of maximizing designs")
    return scores


def calibration_verify(c):
    data = read("prior-data.json")
    correction = read("service-bulletin.json")
    prior = read("prior-receipt.json")
    rows = data["readings"]
    rows[correction["reading_index_zero_based"]]["interval"] = correction["replacement_interval"]
    total, obj = data["total"],data["response"]
    def dot(row,x):
        return sum(a*b for a,b in zip(row,x))
    def feasible(x):
        return (len(x)==7 and all(type(i) is int and i>=0 for i in x) and sum(x)==total
                and all(r["interval"][0]<=dot(r["coefficients"],x)<=r["interval"][1] for r in rows))
    for key in ("min","max"):
        valkey = {"min":"minimum","max":"maximum"}[key]
        x = c[key+"_witness"]
        check(feasible(x) and dot(obj,x)==c[valkey],"incorrect endpoint witness")
        check(c["old_"+key+"_feasible"] is feasible(prior[key+"_witness"]),"incorrect prior assessment")
    count,smallest,largest=0,None,None
    def explore(prefix,remainder):
        nonlocal count,smallest,largest
        if len(prefix)<5:
            for i in range(remainder+1):
                explore(prefix+(i,),remainder-i)
            return
        low,high=0,remainder
        for r in rows:
            a=r["coefficients"]
            base=dot(a[:5],prefix)+a[6]*remainder
            slope=a[5]-a[6]
            l,h=(bound-base for bound in r["interval"])
            if slope<0:
                slope,l,h=-slope,-h,-l
            if slope==0:
                if not l<=0<=h:
                    return
            else:
                low=max(low,-((-l)//slope))
                high=min(high,h//slope)
            if low>high:
                return
        count += high-low+1
        endpoints = [dot(obj,prefix+(f,remainder-f)) for f in (low,high)]
        smallest = min(endpoints if smallest is None else endpoints+[smallest])
        largest = max(endpoints if largest is None else endpoints+[largest])
    explore((),total)
    check((count,smallest,largest)==(c["count"],c["minimum"],c["maximum"]),
          "incorrect census size or response bounds")


def main():
    try:
        certificate = json.load(sys.stdin)["response"]["certificate"]
        for section,fields in (("array",("guarantee","optimal_designs")),
                               ("calibration",("count","minimum","maximum"))):
            check(all(type(certificate[section][f]) is int for f in fields),
                  "expected an integer result")
        calibration_verify(certificate["calibration"])
        scores = array_verify(certificate["array"])
        result = dict(status="verified",detail=f"All calibration results and global design multiplicity checked. Design scores {scores}.",
                      verified_claim="Both exact finite results and all witnesses in the certificate satisfy the brief.")
    except (ValueError,KeyError,IndexError,TypeError) as error:
        result = dict(status="unresolved",detail=str(error))
    print(json.dumps(result))


if __name__=="__main__":
    main()
