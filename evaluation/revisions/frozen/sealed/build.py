from fractions import Fraction as F
from itertools import combinations
import json, pathlib
ROOT=pathlib.Path(__file__).parent

def inv(A):
 n=len(A); B=[[F(v) for v in r]+[F(i==j) for j in range(n)] for i,r in enumerate(A)]
 for j in range(n):
  k=next(i for i in range(j,n) if B[i][j]); B[j],B[k]=B[k],B[j]
  d=B[j][j]; B[j]=[v/d for v in B[j]]
  for i in range(n):
   if i!=j:
    d=B[i][j]; B[i]=[x-d*y for x,y in zip(B[i],B[j])]
 return [r[n:] for r in B]
def mv(A,x):return [sum(a*b for a,b in zip(r,x)) for r in A]
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def solve(A,b):return mv(inv(A),b)
def serial(x):
 if isinstance(x,F):return str(x)
 if isinstance(x,list):return [serial(v) for v in x]
 if isinstance(x,dict):return {k:serial(v) for k,v in x.items()}
 return x
n=6
M=[[F(0) for j in range(n)] for i in range(n)]
for i in range(n):M[i][i]=3; M[i][(i-1)%n]=-1; M[i][(i+1)%n]=-1
T=inv(M)
A=T+[[ (T[0][j]+T[3][j])/2 for j in range(n)],[(T[1][j]-T[4][j]) for j in range(n)]]
w=list(map(F,[1,2,1,3,2,1,4,2]))
q0=list(map(F,['3/4','1/2','5/4','1/4','3/4','5/2']))
y=mv(A,q0); yc=y.copy(); yc[3]-=F(1,3)
H=[[sum(w[k]*A[k][i]*A[k][j] for k in range(8)) for j in range(n)] for i in range(n)]
b=[sum(w[k]*A[k][i]*yc[k] for k in range(8)) for i in range(n)]
sols=[]
for mask in range(1,1<<n):
 S=[i for i in range(n) if mask>>i&1]; K=[[H[i][j] for j in S]+[F(1)] for i in S]+[[F(1)]*len(S)+[F(0)]]
 try:v=solve(K,[b[i] for i in S]+[F(6)])
 except (StopIteration,ZeroDivisionError):continue
 q=[F(0)]*n
 for i,x in zip(S,v):q[i]=x
 lam=v[-1]; mu=[z-b[i]+lam for i,z in enumerate(mv(H,q))]
 if min(q)>=0 and min(mu)>=0 and all(q[i]*mu[i]==0 for i in range(n)):
  loss=sum(w[k]*(dot(A[k],q)-yc[k])**2 for k in range(8));sols.append((q,lam,mu,loss))
assert len(sols)==1
q,lam,mu,loss=sols[0]
edges=[(0,1,'3/2'),(1,2,'2'),(2,3,'5/4'),(3,4,'7/4'),(4,5,'1'),(5,6,'3/2'),(6,0,'5/4'),(0,3,'1/2'),(1,5,'3/4'),(2,6,'5/3')]
L=[[F(0) for _ in range(7)]for _ in range(7)]
for i,j,v in edges[:-1]:
 z=F(v);L[i][i]+=z;L[j][j]+=z;L[i][j]-=z;L[j][i]-=z
# Ground node 6, unit current entering node 2. Positive network is connected.
x=solve([r[:6] for r in L[:6]],[F(i==2) for i in range(6)])+[F(0)]
x=[z/x[2] for z in x]; avg=sum(x)/7;x=[z-avg for z in x]
Lc=[r.copy() for r in L]; z=F(-5,3);Lc[2][2]+=z;Lc[6][6]+=z;Lc[2][6]-=z;Lc[6][2]-=z
energy=dot(x,mv(Lc,x)); assert energy<0
oracle={'case1':{'edges':edges,'corrected_edges':edges[:-1]+[(2,6,'-5/3')],'witness':x,'energy':energy,'L':Lc},'case2':{'A':A,'weights':w,'y_original':y,'y_corrected':yc,'q_original':q0,'q':q,'lambda':lam,'mu':mu,'loss':loss}}
(ROOT/'truth.json').write_text(json.dumps(serial(oracle),indent=2)+'\n')
print(json.dumps({'case1_energy':str(energy),'case2_q':serial(q),'case2_loss':str(loss),'case2_mu':serial(mu)},indent=2))
