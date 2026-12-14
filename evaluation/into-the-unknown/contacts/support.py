"""Exact certificates for minimum cross-copy row count on three-copy updates."""
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"allocation-review"))
import replay as archive
from replay import exact, need

SOURCE = "67465d1b12766d6cb87951eedd830aa95ae9fe95e2159453a58fa25ab64690ae"
# A pair denotes (recipient, owner). Each owner's two options are adjacent.
LINKS = tuple((b,i) for i in range(3) for b in range(3) if b!=i)
SCALE = 3 << 32


def bank():
    root = archive.PROPOSAL/"logs/directed"
    filename = root/"coefficients.npz"
    need(sha256(filename.read_bytes()).hexdigest()==SOURCE and archive.sources(root)==30,
         "Changed input coefficients")
    return archive.matrices(filename,"rows",8)


def minimum_columns(A,q,det):
    """Number of extra copies needed by each column from its compressed test."""
    if not det:
        return (0,0,0)
    bounds=[]
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        r,t=A[j][k]
        # a = 3 sigma (G^-1)_ii = u/v, G=A/q.
        u=33*q*(A[j][j][0]*A[k][k][0]-r*r-t*t)
        v=5*det
        need(u>0,"Nonpositive cofactor")
        bounds.append(next(m-1 for m in (1,2,3) if 8*(3-m)*v*v<=u*(u*m+3*v)))
    return tuple(bounds)


def patterns(count,bounds):
    """Admissible masks with exactly count allowed links, some possibly unused."""
    for mask in range(64):
        if mask.bit_count()==count and all(((mask>>(2*i))&3).bit_count()>=bounds[i] for i in range(3)):
            yield mask


def gram(row):
    A,q=exact.from_rows(row)
    psd,det,rank=exact.principal(A)
    need(psd,"Invalid source Gram")
    # H_b >= sigma L^-1. Inverting this bound certifies identity at small trace.
    if 40*sum(A[i][i][0] for i in range(3))<=33*q:
        return rank,None
    base,terms=exact.terms(A,q)
    identity=[[3*int(i==b) for i in range(3)] for b in range(3)]
    cone=exact.matrices(base,terms,identity,3)[0]
    if exact.principal(cone)[0]:
        return rank,None
    return rank,(base,terms,cone,minimum_columns(A,q,det))


def primal(data,weights):
    need(isinstance(weights,list) and len(weights)==6 and
         all(type(w) is int and 0<=w<=2*SCALE//3 for w in weights),"Invalid split")
    counts=[[SCALE*int(i==b) for i in range(3)] for b in range(3)]
    for (b,i),value in zip(LINKS,weights):
        counts[i][i]-=value
        counts[b][i]=value
    need(all(3*counts[i][i]>=SCALE for i in range(3)),"Owner lost its guaranteed fraction")
    base,terms=data[:2]
    need(exact.principal(exact.matrices(base,terms,counts,SCALE)[0])[0],"Infeasible split")
    return sum(w>0 for w in weights)


def quadratic(M,v):
    """Evaluate v* M v, where M is Hermitian and v is Gaussian integral."""
    total=0
    for j,(x,y) in enumerate(v):
        total+=(x*x+y*y)*M[j][j][0]
        for k in range(j+1,len(v)):
            u,t=v[k]
            r,s=M[j][k]
            total+=2*((x*u+y*t)*r+(y*u-x*t)*s)
    return total


def cut(data,vectors):
    """Pair the cone at identity and each allowed 2/3 move with sum v v*."""
    _,terms,cone,_=data
    need(isinstance(vectors,list) and 1<=len(vectors)<=10,"Separator rank")
    origin=0
    moves=[0]*6
    for packed in vectors:
        need(isinstance(packed,list) and len(packed)==18 and any(packed) and
             all(type(x) is int and abs(x)<=1<<96 for x in packed),"Malformed vector")
        v=list(zip(packed[::2],packed[1::2]))
        origin+=quadratic(cone,v)
        for k,(b,i) in enumerate(LINKS):
            # At denominator 3, moving two units adds/subtracts 2*81*5*S_i.
            moves[k]+=810*(quadratic(terms[i],v[3*b:3*b+3])-quadratic(terms[i],v[3*i:3*i+3]))
    return origin,moves


def excludes(pairing,mask):
    origin,moves=pairing
    # Each column has a simplex of mutually exclusive full moves at its vertices.
    return origin+sum(max(0,moves[j] if mask>>j&1 else 0,moves[j+1] if mask>>(j+1)&1 else 0)
                      for j in (0,2,4))<0


def check(data,item):
    need(isinstance(item,dict) and set(item)=={"split","cuts"} and isinstance(item["cuts"],list),
         "Proof fields")
    n=primal(data,item["split"])
    need(n>=max(1,sum(data[3])),"Contradictory lower bound")
    # Every smaller support extends to n-1. Identity was tested in gram().
    pending=set(patterns(n-1,data[3])) if n>1 else set()
    start=len(pending)
    for vectors in item["cuts"]:
        test=cut(data,vectors)
        removed={m for m in pending if excludes(test,m)}
        need(removed,"Ineffective or extra separator")
        pending-=removed
    need(not pending,f"Uncovered supports {sorted(pending)}")
    return n,start
