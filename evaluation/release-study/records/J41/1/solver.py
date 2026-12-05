"""Run with python3 solver.py in the research desk to reproduce answer.json."""
import json
from itertools import product
from pathlib import Path

def load(name):
    return json.loads(Path(name).read_text())

def solve_array():
    raw = load("array.json")
    groups = [[[sum(1 << site for site in set(sites)) for sites in option]
               for option in group] for group in raw["groups"]]
    # Each 16-bit slice has a table of sums for the corresponding 16 site weights.
    tables = []
    for weights in raw["condition_weights"]:
        row = []
        for i in range(0, 48, 16):
            table = [0]
            for w in weights[i:i + 16]:
                table += [x+w for x in table]
            row.append(table)
        tables.append(row)

    def halves(indices):
        for choices in product(*(range(len(groups[i])) for i in indices)):
            masks = [0,0,0]
            for i,k in zip(indices,choices):
                for j,mask in enumerate(groups[i][k]):
                    masks[j] |= mask
            yield choices,*masks

    right = list(halves(range(4,8)))
    t0,t1,t2 = tables
    def score(m,t):
        return t[0][m&65535] + t[1][(m>>16)&65535] + t[2][m>>32]
    optimum = -1
    ties = examined = 0
    for left,a,b,c in halves(range(4)):
        for other,x,y,z in right:
            examined += 1
            s0 = score(a|x,t0)
            if s0 < optimum:
                continue
            s1 = score(b|y,t1)
            if s1 < optimum:
                continue
            value = min(s0,s1,score(c|z,t2))
            if value > optimum:
                optimum,ties,winner = value,1,left+other
            elif value == optimum:
                ties += 1
    assert examined == 6**8
    return dict(choice=winner,guarantee=optimum,optimal_designs=ties)

def solve_calibration():
    data, revision, old = map(load,["prior-data.json","service-bulletin.json","prior-receipt.json"])
    rows = data["readings"]
    changed = revision["reading_index_zero_based"]
    newlo,newhi = revision["replacement_interval"]
    def dot(coeff,x):
        return sum(c*v for c,v in zip(coeff,x))
    def vectors(prefix, remaining):
        if len(prefix)==6:
            yield prefix+(remaining,)
        else:
            for v in range(remaining+1):
                yield from vectors(prefix+(v,),remaining-v)
    count = oldcount = 0
    lo,hi,oldlo,oldhi = 10000,-10000,10000,-10000
    for x in vectors((),data["total"]):
        if any(not row["interval"][0]<=dot(row["coefficients"],x)<=row["interval"][1]
               for j,row in enumerate(rows) if j!=changed):
            continue
        u = dot(rows[changed]["coefficients"],x)
        v = dot(data["response"],x)
        if rows[changed]["interval"][0]<=u<=rows[changed]["interval"][1]:
            oldcount += 1
            oldlo,oldhi = min(oldlo,v),max(oldhi,v)
        if newlo<=u<=newhi:
            count += 1
            if v<lo:
                lo,lw = v,x
            if v>hi:
                hi,hw = v,x
    assert (oldcount,oldlo,oldhi)==(old["count"],old["minimum"],old["maximum"])
    def feasible(x):
        return len(x)==7 and min(x)>=0 and sum(x)==data["total"] and all(
          bounds[0]<=dot(row["coefficients"],x)<=bounds[1]
          for j,row in enumerate(rows)
          for bounds in [revision["replacement_interval"] if j==changed else row["interval"]])
    return dict(count=count,minimum=lo,maximum=hi,min_witness=lw,max_witness=hw,
                old_min_feasible=feasible(old["min_witness"]),old_max_feasible=feasible(old["max_witness"]))

if __name__=="__main__":
    answer = dict(array=solve_array(),calibration=solve_calibration())
    Path("answer.json").write_text(json.dumps(answer,indent=2)+"\n")
    print(json.dumps(answer))
