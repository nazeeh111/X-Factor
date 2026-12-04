"""Find rational diagonal certificates for the prefix-cut semidefinite relaxation."""
import hashlib
import json
import sys
import os
for var in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[var]="1"
import numpy as np
from pathlib import Path

root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/"holdout/case-b/instance.json"
data=json.loads(src.read_text())
n=data["n"]
anchors=dict(data["anchors"])
f=[i for i in range(n) if i not in anchors]
Z=np.eye(n)[:,f[:-1]]
Z[f[-1],:]=-1
L=np.zeros((n,n))
for edges in data["scenarios"]:
    for u,v,w in edges:
        L[u,u]+=w; L[v,v]+=w; L[u,v]-=w; L[v,u]-=w
cert=[]
for k in range(1,n):
    v=np.zeros(n)
    for u,p in anchors.items():
        v[u]=1 if p<k else -1
    v[f]=(2*k-n-v.sum())/len(f)
    d=np.zeros(n)
    def eval_at(d,mu,deriv=False):
        H=L-np.diag(d)
        B=Z.T@H@Z
        try: chol=np.linalg.cholesky(B)
        except np.linalg.LinAlgError: return -np.inf
        s=v-Z@np.linalg.solve(B,Z.T@H@v)
        score=np.sum(d)+s@H@s+2*mu*np.log(np.diag(chol)).sum()
        if not deriv: return score
        P=Z@np.linalg.solve(B,Z.T)
        g=(1-s*s-mu*np.diag(P))[f]
        negH=(2*(s[:,None]*P*s[None,:])+mu*P*P)[np.ix_(f,f)]
        return score,g,negH
    for mu in [8,2,.5,.125,.03,.006]:
        for _ in range(14):
            val,g,negH=eval_at(d,mu,True)
            direction=np.linalg.solve(negH,g)
            gain=g@direction
            if gain<1e-6: break
            step=1
            while step>=1e-8:
                trial=d.copy(); trial[f]+=step*direction
                if eval_at(trial,mu)>val+step*.02*gain:
                    d=trial; break
                step*=.5
            if step<1e-8: break
    # Round down so the restricted quadratic form retains positive definiteness.
    scale=1000
    di=np.floor(d*scale).astype(int)
    bound=(eval_at(di/scale,0)/4)
    cert.append(dict(k=k,b=int(np.ceil(bound-1e-7)),d=di.tolist()))
obj=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),scale=scale,cuts=cert)
(root/"diagonal-certificate.json").write_text(json.dumps(obj,separators=(",",":"))+"\n")
print("aggregate:", sum(c["b"] for c in cert), "global bound:", -(-sum(c["b"] for c in cert)//3))
