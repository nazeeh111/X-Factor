"""Forward population generating-function coefficients with exact counts and extremal responses."""
import json,sys
from pathlib import Path

def expand(n, levels, weights, maxfirst, maxsecond):
    # Key is (occupancy, first moment, second moment).
    states={(0,0,0):(1,0,0)}
    for e,w in zip(levels,weights):
        prev=states
        states={}
        for (used,m,q),(count,lo,hi) in prev.items():
            for k in range(n-used+1):
                a,b,c=used+k,m+e*k,q+e*e*k
                if b>maxfirst or c>maxsecond:break
                key=(a,b,c); low,high=lo+w*k,hi+w*k
                if key in states:
                    cnt,l,h=states[key];states[key]=(cnt+count,min(l,low),max(h,high))
                else: states[key]=(count,low,high)
    return {(m,q):v for (u,m,q),v in states.items() if u==n}

def audit(d):
    levels=d['levels'];ws=d['response'];total=d['count_total'];low=d['count_low']
    m=d['moment1'];qa,qb=d['moment2_range']
    bottom=expand(low,levels[:5],ws[:5],m,qb)
    result={}
    for last in range(total-low+1):
        M=m-last*levels[-1]; Q=qb-last*levels[-1]**2;lows=[];highs=[];count=0
        if M>=0 and Q>=0:
            part=expand(total-low-last,levels[5:9],ws[5:9],M,Q)
            for (sm,sq),(mult,l,h) in part.items():
                for q in range(qa,qb+1):
                    value=bottom.get((M-sm,q-last*levels[-1]**2-sq))
                    if value:
                        c,v,z=value;count+=mult*c;lows.append(v+l+last*ws[-1]);highs.append(z+h+last*ws[-1])
        result[str(last)]=dict(count=count,lo=min(lows,default=None),hi=max(highs,default=None))
    return result

if __name__=='__main__':
    d=json.loads(Path(sys.argv[1]).read_text());a=json.loads(Path(sys.argv[2]).read_text());s=audit(d)
    assert s==a['slices']
    assert sum(r['count'] for r in s.values())==a['count']
    print('All marginal counts and extrema agree by independent forward coefficient recursion.')
