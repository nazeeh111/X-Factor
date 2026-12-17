"""Cross-check item-level mechanism, search for nearby grid errors and test small lower witnesses."""
from itertools import combinations
from math import gcd
import contextlib,io
from shortcuts import data,test,trials
import tasks
with contextlib.redirect_stdout(io.StringIO()):
    import reconstruct_ab as ab
    import reconstruct_c as cc

def check_graph(stage):
    d=data(1,stage)
    L,inv,det,pairs=ab.graph(d['A']+d['B']+d['C'],12)
    peak=max(k for k,f in pairs.values())
    assert [[u,v,k] for (u,v),(k,f) in pairs.items()]==tasks.KEY['R01'][stage-1]['orders']
    winners=[(u,v,f) for (u,v),(k,f) in pairs.items() if k==peak]
    copied=[]
    for u,v,f in winners:
        r=tasks.grade('R01',stage,dict(pair=[u,v],period=peak,fire=f,modulus=peak,potential=f))
        copied.append(r['checks']['s11'])
        assert r['checks']['s11']==(gcd(([0]+f)[u]-([0]+f)[v],peak)==1)
    print("R01",stage,"all orders match, maximizers with copied fire",sum(copied),"of",len(winners))

def check_filter(lane):
    d=data(3,lane)
    eligible=cc.all_h
    candidates=[]
    for h in eligible:
        co=cc.coefs[h]
        if any(cc.tier_grid(co,q,lane)>6000 for q in cc.coarse):
            continue
        v=cc.tier(h,lane)
        if v<=6000:
            candidates.append([v,list(h)])
    assert sorted(candidates)==tasks.KEY['R03'][lane-1]['candidates']
    print("R03",lane,'all qualifying candidates match',len(candidates))
    for h in eligible:
        coarse=max(cc.tier_grid(cc.coefs[h],q,lane) for q in cc.coarse)
        # Only test designs whose peak is not plausibly a band endpoint.
        if any(cc.tier_grid(cc.coefs[h],q,lane)==coarse for q in (-1000,-250,750,1000)):
            continue
        fine,q,s=trials(h,cc.qs,lane)
        try:
            exact=cc.tier(h,lane)
        except AssertionError:
            continue
        if exact>fine:
            print("R03",lane,h,"grid tier",fine,"continuous",exact)
            for j in range(-20,21):
                from fractions import Fraction
                x=q+Fraction(j,20)
                if any(l<=x<=r for l,r in cc.bands):
                    y=cc.val(cc.poly(h,lane,s),x)
                    if abs(y)>fine*10**9:
                        print("counterpoint q",x,"delta",s,"scaled error",abs(y)/10**9)
                        break
            break
    for q in (-1000,-750,-500,-250,750,1000):
        s=min(cc.tier_grid(cc.coefs[h],q,lane) for h in eligible)
        print("R03",lane,'single probe floor',q,s)
    threshold=4000
    simple=[-1000,-750,-500,-250,750]
    for r in range(1,6):
        poss=[probes for probes in combinations(simple,r) if all(any(cc.tier_grid(cc.coefs[h],q,lane)>=threshold for q in probes) for h in eligible)]
        if poss:
            print("R03",lane,'simple witnesses for 4000',poss)
            break
for j in (1,2):
    check_graph(j)
    check_filter(j)
