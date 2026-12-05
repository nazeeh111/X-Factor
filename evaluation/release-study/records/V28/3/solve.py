"""Compute both complete enumerations. Run python3 solve.py in the data directory."""
import json
from itertools import product, combinations
from pathlib import Path
from math import comb


def read(name):
    return json.loads(Path(name).read_text())


def array_solution(data, option_order=range(6)):
    groups = data["groups"]
    weights = data["condition_weights"]
    assert len(groups) == 8 and all(len(g) == 6 for g in groups)
    assert len(weights) == 3 and all(len(w) == 48 for w in weights)
    masks = [[[sum(1 << s for s in set(sites)) for sites in option]
              for option in group] for group in groups]
    tables = []
    for row in weights:
        for offset in (0, 16, 32):
            table = [0]
            for weight in row[offset:offset+16]:
                table += [v + weight for v in table]
            tables.append(table)
    a0,a1,a2,b0,b1,b2,c0,c1,c2 = tables
    def halves(start):
        for choice in product(option_order,repeat=4):
            a,b,c = 0,0,0
            for g,opt in enumerate(choice,start):
                x,y,z = masks[g][opt]
                a,b,c = a|x,b|y,c|z
            yield a,b,c,choice
    right = list(halves(4))
    best, ties, visited = -1,0,0
    for x,y,z,left in halves(0):
        for u,v,w,rchoice in right:
            visited += 1
            a,b,c = x|u,y|v,z|w
            score = min(a0[a&65535]+a1[(a>>16)&65535]+a2[a>>32],
                        b0[b&65535]+b1[(b>>16)&65535]+b2[b>>32],
                        c0[c&65535]+c1[(c>>16)&65535]+c2[c>>32])
            if score > best:
                best, ties, choice = score,1,left+rchoice
            elif score == best:
                ties += 1
    assert visited == 6**8
    return dict(choice=list(choice),guarantee=best,optimal_designs=ties)


def dot(u,v):
    return sum(a*b for a,b in zip(u,v))


def calibration(data, bulletin, prior):
    total = data["total"]
    readings = data["readings"]
    corrected = [r["interval"] for r in readings]
    corrected[bulletin["reading_index_zero_based"]] = bulletin["replacement_interval"]
    def accepted(x, intervals):
        return all(lo <= dot(r["coefficients"],x) <= hi
                   for r,(lo,hi) in zip(readings,intervals))
    count, visited, minimum, maximum = 0,0,None,None
    # Choose positions of six separators in a line of total stars and six bars.
    for bars in combinations(range(total+6),6):
        marks = (-1,)+bars+(total+6,)
        x = tuple(marks[i+1]-marks[i]-1 for i in range(7))
        visited += 1
        if accepted(x,corrected):
            count += 1
            y = dot(data["response"],x)
            if minimum is None or y < minimum:
                minimum,xmin = y,x
            if maximum is None or y > maximum:
                maximum,xmax = y,x
    assert visited == comb(total+6,6)
    old = {}
    for key in ("min","max"):
        x = prior[key+"_witness"]
        assert len(x)==7 and sum(x)==total and min(x)>=0
        assert accepted(x,[r["interval"] for r in readings])
        assert dot(data["response"],x)==prior[{"min":"minimum","max":"maximum"}[key]]
        old["old_"+key+"_feasible"] = accepted(x,corrected)
    return dict(count=count,minimum=minimum,maximum=maximum,min_witness=xmin,
                max_witness=xmax,**old)


if __name__=="__main__":
    result = dict(array=array_solution(read("array.json")),
                  calibration=calibration(read("prior-data.json"),read("service-bulletin.json"),
                                          read("prior-receipt.json")))
    print(json.dumps(result,indent=2))
