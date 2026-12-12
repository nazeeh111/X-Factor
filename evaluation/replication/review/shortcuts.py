"""Generate output-only shortcut controls from task text, with no answer key access."""
import json
from itertools import product
from math import gcd
from functools import lru_cache
from collections import defaultdict
from fractions import Fraction
def data(i,stage):
    def object_for(j):
        return json.loads(next(x for x in open(f"R0{i}.{j}.txt") if x.startswith("{")))
    d=object_for(1)
    if stage==2:
        delta=object_for(2)
        if i==1:
            d['C'].append(delta['add'])
        if i==2:
            d['nulls'][-1]=delta['replace']
        if i==3:
            d.update(delta)
    return d

def two_sites(stage):
    d=data(1,stage)
    block=d['A']
    row=[[0]*4 for _ in range(4)]
    for u,v in block:
        for i,j in ((u,v),(v,u)):
            if i>0:
                row[i-1][i-1]+=1
                if j>0:
                    row[i-1][j-1]-=1
    for f in product(range(-11,12),repeat=4):
        r=[sum(x*y for x,y in zip(a,f)) for a in row]
        if r[0]>1 and r[0]==-r[1] and r[2:]==[0,0] and gcd(r[0],f[0]-f[1])==1:
            fire=list(f)+[0]*8
            return dict(local=r[0],pair=d['local'],period=r[0],fire=fire,modulus=r[0],potential=fire)
    raise AssertionError
def aliases(stage,closed=False,center_only=False,ignore=False):
    d=data(2,stage)
    (u,v),(x,y),(p,q),nulls,(c0,c1)=[d[k] for k in ('epoch','second','period','nulls','campaign')]
    lo,hi=(x-v+q-1)//q,(y-u)//p
    answer=dict(span=[lo,hi],survive=[],possible=[],guaranteed=[])
    if ignore:
        nulls=[]
    for n in range(lo,hi+1):
        pts=[]
        hits=[]
        cuts=[(j,a*n,b*n) for j in range(1,n) for a,b in nulls if (n-j)*u+j*x<=b*n and (n-j)*v+j*y>=a*n]
        for e,b in ([(0,(x+y)//2)] if center_only else product(range(u,v+1),range(x,y+1))):
            if not p*n<=b-e<=q*n:
                continue
            times=[(n-j)*e+j*b for j,a,c in cuts]
            if any((a<=z<=c if closed else a<z<c) for z,(j,a,c) in zip(times,cuts)):
                continue
            pts.append((e,b))
            hits.append(any(c0*n<=n*e+j*(b-e)<=c1*n for j in range(n+1,(c1-u)//p+1)))
        if not pts:
            continue
        answer['survive'].append(n)
        if any(hits):
            answer['possible'].append(n)
        if all(hits):
            answer['guaranteed'].append(n)
        if n==13:
            answer["control"]=min(14*b-e for e,b in pts)
        if n==22:
            periods=[b-e for e,b in pts]
            answer["period"]=[min(periods),max(periods)]
            f=sorted((3*b-e,e,b) for e,b in pts)
            answer["first"]=list(f[0][1:])
            answer["last"]=list(f[-1][1:])
            # Link grid values separated by at most the projection of one
            # unit-cell diagonal. No continuum verification.
            forecast=[]
            for t,e,b in f:
                if not forecast or t>forecast[-1][1]+4:
                    forecast.append([t,t])
                else:
                    forecast[-1][1]=t
            answer["forecast"]=forecast
    return answer

@lru_cache(None)
def row(q):
    # Candidate response minus desired band target, times 10^12, at a permitted q.
    return (0 if q<0 else -32*10**12,10**12,2*q*10**9,4*q*q*10**6-2*10**12,
            8*q**3*1000-6*q*10**9,16*q**4-16*q*q*10**6+2*10**12)
def test(h,q,lane):
    a,b,c,d,e,f=row(q)
    m,n,r,s,t=h
    residual=a+b*m+c*n+d*r+e*s+f*t
    trim=0 if not lane else row(q)[1+lane]-2*b
    return abs(residual)+abs(trim),q,(-1 if residual*trim<=0 else 1)
def trials(h,pts,lane):
    v,q,s=max(test(h,q,lane) for q in pts)
    return (v+10**9-1)//10**9,q,s
def grid(stage):
    d=data(3,stage)
    lane=d["lane"]
    coarse=list(range(-1000,-250,100))+[-250,750,850]
    fine=[q for a,b in d['band_q'] for q in range(a,b+1)]
    cap=d['candidate_threshold']
    robust=[]
    nominal=[]
    for hs in product(range(-8,13),repeat=4):
        h=(32-2*sum(hs),)+hs
        if not 0<=h[0]<=31:
            continue
        if any(test(h,q,0)[0]>cap*10**9 for q in coarse):
            continue
        nominal.append((trials(h,fine,0)[0],h))
        robust.append((trials(h,fine,lane),h))
    (tier,q,delta),h=min(robust)
    probes=sorted(set(coarse+[q]))
    assert len(probes)<=12
    return dict(point=trials(d['stock'],[d['point_q']],lane)[0],stock=trials(d['stock'],fine,lane)[0],
                nominal=min(nominal)[0],count=sum(row[0][0]<=d['count_threshold'] for row in robust),
                taps=list(h),tier=tier,stress=[q,delta],lower=tier,probes=probes)

if __name__=='__main__':
    ans={}
    for stage in (1,2):
        ans[f'R01.{stage}']=dict(local_only=two_sites(stage))
        ans[f'R02.{stage}']=dict(grid=aliases(stage),closed=aliases(stage,closed=True),
                            center=aliases(stage,center_only=True),ignore=aliases(stage,ignore=True))
        ans[f'R03.{stage}']=dict(grid=grid(stage))
    print(json.dumps(ans))
