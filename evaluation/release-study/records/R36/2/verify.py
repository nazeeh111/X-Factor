"""Stand-alone checker: read native X Factor packet on stdin and print a verdict."""
import json
from pathlib import Path
import sys


def read(name):
    return json.loads(Path(name).read_text())


def require(cond, reason):
    if not cond:
        raise ValueError(reason)


def dot(row, x):
    return sum(p*q for p,q in zip(row,x))


def check_array(a):
    data = read("array.json")
    groups = data["groups"]
    weights = data["condition_weights"]
    choice = a["choice"]
    goal = a["guarantee"]
    require(type(goal) is int and type(a["optimal_designs"]) is int, "Invalid array score or count")
    require(len(choice) == len(groups) and all(type(c) is int and 0 <= c < len(g) for c,g in zip(choice,groups)), "Invalid alternative")
    union = [set() for _ in weights]
    for g,c in zip(groups,choice):
        for j,s in enumerate(g[c]):
            union[j].update(s)
    readings = [sum(w[i] for i in s) for w,s in zip(weights,union)]
    require(min(readings) == goal, "Witness guarantee mismatch")

    def bits(sites):
        return sum(1 << i for i in set(sites))
    def merge(x,y):
        return tuple(i | j for i,j in zip(x,y))
    options = [[tuple(bits(s) for s in opt) for opt in g] for g in groups]
    zero = (0,)*len(weights)
    suffix = [zero for _ in range(len(groups)+1)]
    for i in reversed(range(len(groups))):
        s = suffix[i+1]
        for opt in options[i]:
            s = merge(s,opt)
        suffix[i] = s
    # Each binary digit of the weights contributes a count times its place value.
    planes = [[bits(i for i,v in enumerate(w) if v & (1 << b)) for b in range(max(w).bit_length())] for w in weights]
    def value(mask,p):
        return sum((mask & plane).bit_count() << b for b,plane in enumerate(p))
    winners = []
    def walk(depth, masks, prefix):
        potential = merge(masks,suffix[depth])
        scores = [value(m,p) for m,p in zip(potential,planes)]
        if min(scores) < goal:
            return
        if depth == len(groups):
            require(min(scores) == goal, "A design beats the proposed optimum")
            winners.append(prefix)
        else:
            for k,opt in enumerate(options[depth]):
                walk(depth+1,merge(masks,opt),prefix+(k,))
    walk(0,zero,())
    require(len(winners) == a["optimal_designs"] and tuple(choice) in winners,"Incorrect optimum multiplicity")
    return winners


def check_census(c):
    data = read("prior-data.json")
    patch = read("service-bulletin.json")
    rows = data["readings"]
    rows[patch["reading_index_zero_based"]]["interval"] = patch["replacement_interval"]
    def valid(x):
        return (len(x) == len(data["quantities"]) and all(type(i) is int and i >= 0 for i in x)
                and sum(x) == data["total"] and all(r["interval"][0] <= dot(r["coefficients"],x) <= r["interval"][1] for r in rows))
    prior = read("prior-receipt.json")
    for side,label in (("min","minimum"),("max","maximum")):
        x = c[side+"_witness"]
        require(valid(x) and dot(data["response"],x) == c[label], "Bad corrected endpoint witness")
        require(c["old_"+side+"_feasible"] is valid(prior[side+"_witness"]), "Bad old feasibility assessment")
    values = []
    def grow(prefix,rem):
        free = len(prefix)
        if free == len(data["quantities"])-1:
            x = prefix+[rem]
            if valid(x):
                values.append(dot(data["response"],x))
            return
        # Bounds for each remaining linear form follow from nonnegative free populations summing to rem.
        for row in rows:
            q = row["coefficients"]
            lo,hi = row["interval"]
            known = dot(prefix,q)
            if known + rem*min(q[free:]) > hi or known + rem*max(q[free:]) < lo:
                return
        for n in range(rem+1):
            grow(prefix+[n],rem-n)
    grow([],data["total"])
    stats = (len(values),min(values),max(values))
    require(all(type(c[k]) is int for k in ("count","minimum","maximum")), "Invalid census value type")
    require(stats == (c["count"],c["minimum"],c["maximum"]), "Incorrect census or range")
    return stats


def check(packet):
    require(packet["objective"] == Path("BRIEF.md").read_text(),"Wrong brief")
    cert = packet["response"]["certificate"]
    winners = check_array(cert["array"])
    stats = check_census(cert["calibration"])
    return {"status":"verified","verified_claim":"Exact acoustic maximin coverage and tie count, corrected census cardinality and response extrema, endpoint witnesses and old-witness feasibility.",
            "detail":f"Independent prefix searches found optimal designs {winners} and census (count,min,max) {stats}. All submitted witnesses verified from raw inputs."}


if __name__ == "__main__":
    try:
        result = check(json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        result = {"status":"unresolved", "detail":str(exc)}
    print(json.dumps(result))
