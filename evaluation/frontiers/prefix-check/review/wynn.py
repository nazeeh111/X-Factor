"""A second Q9 source, different from the packet fixture."""
import resource
from probes import labels,describe,members,packet,Counter,matching,time
resource.setrlimit(resource.RLIMIT_CPU,(10,15))
# E. Wynn, arXiv:1201.1647, Appendix pp. 8–9, 190-edge snake.
W=("0120314021 0541021432 1026431450 4134210431 4501432731 2014301263 "
   "2143053102 3053145036 0431402143 1046806104 3145014310 6302143203 "
   "5043203145 3654031405 4375314021 4310451341 0214316504 5314504120 "
   "4501430540").replace(" ","")
P=[0]
for d in W:
    P.append(P[-1]^(1<<int(d)))
assert len(P)==len(set(P))==191
def path(q):
    return all(((x^y).bit_count()==1)==(j==i+1)
               for i,x in enumerate(q) for j,y in enumerate(q) if j>i)
assert path(P)
widths=[W.count(str(j)) for j in range(9)]
assert min(widths)==1
print("Wynn Q9 verified, widths",widths)
adj=labels(8)
stats,negative=Counter(),Counter()
for axis,x in enumerate(widths):
    for side in (0,1):
        # Remove the splitting coordinate and reverse the other eight.
        order = [j for j in reversed(range(9)) if j!=axis]
        def m(d):
            return sum(1<<sum(((v>>j)&1)<<r for r,j in enumerate(order))
                       for v in P if ((v>>axis)&1)==d)
        s,t=m(side),m(1-side)
        k=s&t
        c=side
        p=sum(((v>>axis)&1)==side for v in (0,P[-1]))
        assert k.bit_count()==x
        q=packet.Search(s,t.bit_count(),stats,x==1)
        assert (c,p,k) in q.endpoints() and q.setup(c,p,k)
        answer=q.visit(k,t)
        assert answer and len(answer)==len(P) and path(answer)
        S,ids,deg=describe(s,adj)
        reason=matching.query(8,S,adj,ids,deg,t.bit_count(),c,p,set(members(k)),x==1)
        assert reason=="retained",reason
        # Misidentify every nonminimum direction as the minimum. With only the
        # original T labels available and exactly |T| required, the answer is no.
        if x>1:
            neg=packet.Search(s,t.bit_count(),negative,True)
            if x>190//9:
                assert (c,p,k) not in neg.endpoints()
                negative["cap"]+=1
            else:
                assert (c,p,k) in neg.endpoints() and neg.setup(c,p,k)
                assert neg.visit(k,t) is None
                negative["direction"]+=1
assert stats["tested"]==18 and negative["cap"]+negative["direction"]==16
assert negative["cap"] and negative["direction"]
print("Positive cuts",dict(stats),"wrong minimum controls",dict(negative))
print("CPU seconds",round(time.process_time(),4))
