from itertools import product
from math import comb
from collections import Counter
import json
inp=json.loads(next(s for s in open("R03.1.txt") if s.startswith('{')))
bands=[(-1000,-250),(750,1000)]
stock=tuple(inp['stock'])
def cin(n,d):
    return -(-n//d)
def poly(h,lane,d):
    a,b,c,e,f=h
    if lane==1:
        a-=2*d
        b+=d
    if lane==2:
        a-=2*d
        c+=d
    return ((a-2*c+2*f)*10**12,(2*b-6*e)*10**9,(4*c-16*f)*10**6,8*e*10**3,16*f)
def val(co,q):
    a,b,c,d,e=co
    return a+q*(b+q*(c+q*(d+q*e)))-(32*10**12 if q>0 else 0)
def pad(q,lane):
    return [0,(1000-q)*2*10**9,4*(10**6-q*q)*10**6][lane]
def tier_grid(co,q,lane):
    return cin(abs(val(co,q))+pad(q,lane),10**9)
def bern(co,l,h):
    a=[sum(co[k]*comb(k,i)*l**(k-i)*(h-l)**i for k in range(i,5)) for i in range(5)]
    if l>0:
        a[0]-=32*10**12
    return [sum(a[i]*comb(k,i)*(12//comb(4,i)) for i in range(k+1)) for k in range(5)]
def split(B):
    L,R=[],[]
    for i in range(5):
        L.append(B[0]<<(4-i))
        R.append(B[-1]<<(4-i))
        B=[a+b for a,b in zip(B,B[1:])]
    return L,R[::-1]
def tier(h,lane):
    s=[(bern(poly(h,lane,d),l,r),12*10**9) for l,r in [(-1000,-750),(-750,-500),(-500,-250),(750,1000)] for d in (-1,1)]
    t=0
    while s:
        B,scale=s.pop()
        t=max(t,cin(max(abs(B[0]),abs(B[-1])),scale))
        if max(map(abs,B))<=t*scale:
            continue
        assert scale.bit_length()<300,(h,lane)
        s.extend((half,scale*16) for half in split(B))
    return t
def designs():
    for x in product(range(-8,13),repeat=4):
        a=32-2*sum(x)
        if 0<=a<=31:
            yield (a,)+x
all_h=list(designs())
print("eligible",len(all_h))
coefs={h:poly(h,0,0) for h in all_h}
coarse=[-1000,-250,750,-750,-500,850,-900,-600,-400,-800,900,-300,-950,-350,-450,-550,-650,-700,-850,800,950,1000]
qs=[q for l,r in bands for q in range(l,r+1)]
for lane in [0,1,2]:
    print("lane",lane,"point",tier_grid(coefs[stock],-750,lane),"stock",tier(stock,lane))
    def survivors(probes,limit,base=all_h):
        return [h for h in base if all(tier_grid(coefs[h],q,lane)<=limit for q in probes)]
    coarse_pass=survivors(coarse,6000)
    scores=sorted((tier(h,lane),h) for h in coarse_pass)
    tier0,h0=scores[0]
    print("count <=4500",sum(t<=4500 for t,h in scores),"count <=6000",sum(t<=6000 for t,h in scores),"leaders",scores[:5])
    assert tier0<=6000
    if lane==0:
        continue
    stress=max((cin(abs(val(poly(h0,lane,d),q)),10**9),q,d) for q in qs for d in (-1,1))
    print("stress",stress)
    assert stress[0]==tier0
    probes=[-1000,-250,750]
    live=survivors(probes,tier0-1)
    print(len(live),"post first three")
    while live:
        best=min(qs,key=lambda q:len(survivors([q],tier0-1,live)))
        probes.append(best)
        live=survivors([best],tier0-1,live)
        print("q",best,"remaining",len(live))
        assert len(probes)<=12
    for q in probes[:]:
        cut=[w for w in probes if w!=q]
        if not survivors(cut,tier0-1):
            probes=cut
    print("probes",probes)
    print("candidate threshold exact stress possible",sum(max(tier_grid(coefs[h],q,lane) for q in qs)==t for t,h in scores if t<=6000))
