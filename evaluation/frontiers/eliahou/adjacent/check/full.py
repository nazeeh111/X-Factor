"""Exploratory stronger inequality, no part of the theorem relies on this."""
from time import process_time
start=process_time()
def grid(m,Q):
    # A=a/m and B=b/m. The u cost is exactly 1.
    minimum=[None]*(Q+1)
    ambiguous=[None]*(Q+1)
    examined=0
    for a in range(m+1,2*m):
        for b in range(a,2*m):
            counts=[[0]*m for _ in range(Q+1)]
            cap=(Q+1)*m
            for x in range(0,cap,b):
                for w in range(x,cap,a):
                    f,r=divmod(w,m)
                    counts[f][r]+=1
            S=N=H=F=0
            diff=[0]*m
            for q,cols in enumerate(counts):
                M=sum(cols)
                S+=2*N-F-q*M
                # N is sum of full column lengths at q-1.
                H+=M
                N+=H
                F+=q*M
                if q==0:continue
                value=S
                for z in range(m):
                    if z:
                        h=m-z
                        value+=sum((3*f-2*q)*counts[f][h] for f in range(q+1))
                    examined+=1
                    entry=(value,a,b,z)
                    if minimum[q] is None or entry<minimum[q]: minimum[q]=entry
                    if q*(b-m)+z>=m and (ambiguous[q] is None or entry<ambiguous[q]):
                        ambiguous[q]=entry
                    if value<0:
                        print("Negative abstract example",m,q,a,b,z,value,flush=True)
                        return
            assert S==sum(sum(counts[f])*(Q+1-f)*(Q-2*f) for f in range(Q+1))
    print("Examined",examined,"m",m,"first minima after a possible wrap",ambiguous)
grid(19,35)
grid(30,24)
print("CPU",process_time()-start)
