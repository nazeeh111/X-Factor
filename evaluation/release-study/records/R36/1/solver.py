"""Exact enumeration of both desk instances. Run with Python 3 in this directory."""
from itertools import combinations, product
from math import comb
import json
from pathlib import Path


def load(name):
    return json.loads(Path(name).read_text())


def survey():
    data = load("array.json")
    groups = data["groups"]
    weights = data["condition_weights"]

    def make_mask(sites):
        mask = 0
        for site in sites:
            mask |= 1 << site
        return mask

    options = [[[make_mask(sites) for sites in option] for option in group] for group in groups]
    # Each disjoint sixteen-site table maps a subset mask to its exact weight.
    tables = []
    for w in weights:
        for offset in (0, 16, 32):
            t = [0] * (1 << 16)
            for mask in range(1, len(t)):
                lsb = mask & -mask
                t[mask] = t[mask ^ lsb] + w[offset + lsb.bit_length() - 1]
            tables.append(t)
    t0,t1,t2,t3,t4,t5,t6,t7,t8 = tables

    def half(half_groups):
        out = []
        for c in product(*(range(len(g)) for g in half_groups)):
            masks = [0,0,0]
            for opt, group in zip(c, half_groups):
                for j in range(3):
                    masks[j] |= group[opt][j]
            out.append((*masks, c))
        return out

    left, right = half(options[:4]), half(options[4:])
    best, count, tested = -1, 0, 0
    for a, b, c, prefix in left:
        for x, y, z, suffix in right:
            tested += 1
            m = a | x
            s0 = t0[m & 65535] + t1[(m >> 16) & 65535] + t2[m >> 32]
            if s0 < best:
                continue
            m = b | y
            s1 = t3[m & 65535] + t4[(m >> 16) & 65535] + t5[m >> 32]
            if s1 < best:
                continue
            m = c | z
            s2 = t6[m & 65535] + t7[(m >> 16) & 65535] + t8[m >> 32]
            score = min(s0,s1,s2)
            if score > best:
                best, count, choice = score, 0, prefix + suffix
            if score == best:
                count += 1
    assert tested == 6**8
    def score_tuple(c):
        return [sum(w[s] for s in set().union(*(g[idx][j] for idx,g in zip(c,groups)))) for j,w in enumerate(weights)]
    assert min(score_tuple(choice)) == best
    print("survey tuple", score_tuple(choice), "designs visited", tested)
    return dict(choice=choice, guarantee=best, optimal_designs=count)


def census():
    data = load("prior-data.json")
    correction = load("service-bulletin.json")
    previous = load("prior-receipt.json")
    total = data["total"]
    readings = data["readings"]
    change = correction["reading_index_zero_based"]
    old_interval = readings[change]["interval"]
    new_interval = correction["replacement_interval"]
    rows = [r["coefficients"] for r in readings]
    def measurements(x):
        return [sum(c*t for c,t in zip(row,x)) for row in rows]

    correct = [r["interval"] for r in readings]
    correct[change] = new_interval
    def feasible(x, values):
        return (len(x) == 7 and all(type(i) is int and i >= 0 for i in x) and sum(x) == total
                and all(lo <= y <= hi for y,(lo,hi) in zip(values,correct)))

    endpoints = {}
    for side in ("min", "max"):
        x = previous[side + "_witness"]
        values = measurements(x)
        endpoints["old_" + side + "_feasible"] = feasible(x,values)
        print("old",side,"readings",values)
    # Six bars among total+6 positions split total stars into seven bins.
    count = old_count = tested = 0
    minimum = maximum = old_min = old_max = None
    relevant = [(row,correct[j]) for j,row in enumerate(rows) if j != change]
    for bars in combinations(range(total+6),6):
        tested += 1
        x = tuple(b-a-1 for a,b in zip((-1,)+bars,bars+(total+6,)))
        for row, (lo,hi) in relevant:
            if not lo <= sum(i*j for i,j in zip(row,x)) <= hi:
                break
        else:
            y = sum(i*j for i,j in zip(rows[change],x))
            response = sum(i*j for i,j in zip(data["response"],x))
            if old_interval[0] <= y <= old_interval[1]:
                old_count += 1
                old_min = response if old_min is None else min(old_min,response)
                old_max = response if old_max is None else max(old_max,response)
            if new_interval[0] <= y <= new_interval[1]:
                count += 1
                if minimum is None or response < minimum:
                    minimum,min_witness = response,x
                if maximum is None or response > maximum:
                    maximum,max_witness = response,x
    assert tested == comb(total+6,6)
    assert (old_count,old_min,old_max) == tuple(previous[k] for k in ("count","minimum","maximum"))
    for x in (min_witness,max_witness):
        assert feasible(x,measurements(x))
        print("corrected witness readings", measurements(x))
    print("census candidates",tested)
    return dict(count=count,minimum=minimum,maximum=maximum,min_witness=min_witness,
                max_witness=max_witness,**endpoints)


if __name__ == "__main__":
    answer = dict(array=survey(), calibration=census())
    Path("answer.json").write_text(json.dumps(answer, indent=2) + "\n")
    print(json.dumps(answer))
