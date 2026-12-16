# Independently establish placement maxima for the 342 rows against the record.
from inputs import P,rows
from collections import Counter
for i,t in enumerate(rows,1):
    best=0
    for eps in [1,-1]:
        c=Counter(a-eps*b for a in P for b in t)
        a,m=c.most_common(1)[0]
        if m>best:
            best,shift,sign=m,a,eps
    assert len(set(P)&{shift+sign*x for x in t})==best
    print(i,sign,shift,best,342-best)
