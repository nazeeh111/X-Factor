"""Find rational splits and separating planes. Only support.py decides feasibility."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path
import sys
import time
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning

sys.path.insert(0,str(Path(__file__).resolve().parent))
import support as s


@lru_cache(None)
def domain(mask):
    """Vertices as six-vectors and a first candidate sharing each column equally."""
    options=[]
    equal=np.zeros(6)
    for j in (0,2,4):
        links=[k for k in (j,j+1) if mask>>k&1]
        options.append([np.zeros(6)]+[np.eye(6)[k]*(2/3) for k in links])
        equal[links]=1/(1+len(links))
    return np.array([sum(v) for v in product(*options)]),equal


def integral(z):
    values=[]
    for a,b in zip(z[::2],z[1::2]):
        p,q=[max(0,round(float(x)*s.SCALE)) for x in (a,b)]
        excess=max(0,p+q-2*s.SCALE//3)
        if p>q:
            p-=excess
        else:
            q-=excess
        values.extend((p,q))
    return values


class Planes:
    def __init__(self,row,data,stats):
        self.data=data
        self.stats=stats
        # Orthonormal coordinates on the row span. Transform back before
        # attempting an integer certificate in the unwhitened Gram basis.
        x=np.array(row.flat).reshape(row.shape)
        u,z,_=np.linalg.svd(x,full_matrices=False)
        if z[-1]<=0:
            raise ValueError("Expected full row rank for the numerical search")
        q=np.sqrt(11/5+z*z/3)
        self.back=np.kron(np.eye(3),u/(z*q))
        rows=u*z/q
        terms=rows.conj()[:,:,None]*rows[:,None,:]
        self.origin=np.eye(9,dtype=complex)-np.kron(np.ones((3,3)),np.eye(3)*8/27)
        for b in range(3):
            block=slice(3*b,3*b+3)
            self.origin[block,block]+=terms[b]-terms.mean(axis=0)
        self.delta=np.array([np.kron(np.diag(np.eye(3)[b]-np.eye(3)[i]),terms[i])
                             for b,i in s.LINKS])

    def certificate(self,mask,terms):
        columns=self.back @ np.array(terms).T
        scale=np.max(np.abs(columns))
        for bits in (32,48,60,80):
            def pack(v):
                return [round(float(x)*(1<<bits)/scale) for t in v for x in (t.real,t.imag)]
            proposed=[pack(v) for v in columns.T]
            proof=[v for v in proposed if any(v)]
            pairing=s.cut(self.data,proof)
            if s.excludes(pairing,mask):
                return proof,pairing
        raise ArithmeticError("No exact separator from the proposed rounding")

    def solve(self,mask):
        self.stats["patterns"]+=1
        vertices,z=domain(mask)
        rays=[]
        tests=[]
        for iteration in range(90):
            b=self.origin+np.einsum("i,ijk->jk",z,self.delta)
            e,v=np.linalg.eigh(b)
            if e[0]>-1e-12:
                split=integral(z)
                try:
                    s.primal(self.data,split)
                except ValueError:
                    if e[0]>1e-7:
                        raise
                else:
                    self.stats["equal" if not iteration else "unequal"]+=1
                    return split,None
            u=v[:,0]
            base=np.vdot(u,self.origin@u).real
            scores=np.einsum("i,kij,j->k",u.conj(),self.delta,u).real
            plane=base+vertices@scores
            if plane.max()<-1e-10:
                self.stats["single"]+=1
                return None,self.certificate(mask,[u])
            tests.append(plane)
            rays.append(u)
            # Choose the convex mixture of vertices maximizing the minimum
            # Rayleigh quotient among all directions seen on this support.
            n=len(vertices)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore",message="Unrecognized options.*threads",category=OptimizeWarning)
                res=linprog([0.]*n+[-1.],A_ub=np.column_stack((-np.array(tests),np.ones(len(tests)))),
                            b_ub=np.zeros(len(tests)),A_eq=[n*[1.]+[0.]],b_eq=[1.],
                            bounds=[(0,None)]*n+[(None,None)],method="highs-ds",
                            options=dict(threads=1,primal_feasibility_tolerance=1e-10,
                                         dual_feasibility_tolerance=1e-10))
            self.stats["linear_programs"]+=1
            if not res.success:
                raise ArithmeticError(res.message)
            if res.x[-1]<-1e-10:
                weighted=[r*np.sqrt(-a) for r,a in zip(rays,res.ineqlin.marginals) if a<0]
                self.stats["dual"]+=1
                return None,self.certificate(mask,weighted)
            z=res.x[:-1]@vertices
        raise ArithmeticError("Iteration limit")


def optimize(row,data,stats):
    engine=Planes(row,data,stats)
    proofs=[]
    for count in range(max(1,sum(data[3])),7):
        for mask in s.patterns(count,data[3]):
            if any(s.excludes(c,mask) for _,c in proofs):
                stats["pruned"]+=1
                continue
            split,pair=engine.solve(mask)
            if split is None:
                proofs.append(pair)
                continue
            pending=set(s.patterns(count-1,data[3])) if count>1 else set()
            retained=[]
            for proof,c in reversed(proofs):
                hit={m for m in pending if s.excludes(c,m)}
                if hit:
                    retained.append(proof)
                    pending-=hit
            record={"split":split,"cuts":retained}
            if pending or s.check(data,record)[0]!=count:
                raise ArithmeticError("Incomplete cover")
            return record
    raise ArithmeticError("Uniform solution missing")


def main(destination,subset=None):
    start=time.monotonic(),time.process_time()
    stats=Counter()
    take=None if subset is None else set(map(int,json.loads(subset.read_bytes())))
    proofs={}
    with destination.open("x") as out:
        for index,row in enumerate(s.bank()):
            if take is not None and index not in take:
                continue
            rank,data=s.gram(row)
            stats["input"]+=1
            if data is None:
                stats["identity"]+=1
                continue
            try:
                proof=optimize(row,data,stats)
            except Exception:
                print("Stopped on",index,stats,flush=True)
                raise
            proofs[str(index)]=proof
            print(json.dumps([index,proof],separators=(",",":")),file=out,flush=True)
            if len(proofs)%40==0:
                print(index,len(proofs),stats,flush=True)
    raw=json.dumps(proofs,sort_keys=True,separators=(",",":")).encode()
    with destination.with_suffix(".json.gz").open("xb") as f:
        f.write(gzip.compress(raw,mtime=0))
    print(json.dumps(dict(counts=stats,cpu_s=time.process_time()-start[1],
                          elapsed_s=time.monotonic()-start[0]),sort_keys=True))


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("destination",type=Path)
    cli.add_argument("--subset",type=Path,help="Development only. Use a list of row indices.")
    args=cli.parse_args()
    main(args.destination,args.subset)
