"""Reconstruct the support histogram from the coefficient archive and exact witnesses."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from functools import partial
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import support as s
from support import LINKS, SCALE, HERE, need


def columns(mask):
    return [[i]+[b for k,(b,j) in enumerate(LINKS) if j==i and mask>>k&1] for i in range(3)]


def literal_maxima(data,vectors):
    """Brute-force all vertices, independent of the compressed cost calculation."""
    pair=s.cut(data,vectors)
    base,terms=data[:2]
    values={}
    for dest in product(range(3),repeat=3):
        counts=[[int(i==b)+2*int(dest[i]==b) for i in range(3)] for b in range(3)]
        mat=s.exact.matrices(base,terms,counts,3)[0]
        score=0
        for v in vectors:
            # Expand all entries, including the lower triangle.
            for j in range(9):
                x,y=v[2*j:2*j+2]
                for k in range(9):
                    a,b=mat[j][k]
                    u,w=v[2*k:2*k+2]
                    score+=x*(a*u-b*w)+y*(b*u+a*w)
        values[dest]=score
    for mask in range(64):
        direct=max(values[key] for key in product(*columns(mask)))
        origin,moves=pair
        formula=origin+sum(max([0]+[moves[j] for j,(_,k) in enumerate(LINKS) if i==k and mask>>j&1])
                           for i in range(3))
        need(direct==formula and (direct<0)==s.excludes(pair,mask),"Inexact support bound")


def expect_failure(callback):
    try:
        callback()
    except ValueError:
        return
    raise ValueError("Accepted altered evidence")


def controls():
    def rows(f):
        return s.archive.Matrix((3,8),tuple(complex(f(i,j)) for i in range(3) for j in range(8)))
    for rank,row in enumerate([rows(lambda i,j:0),rows(lambda i,j:8j if not j else 0)]):
        need(s.gram(row)==(rank,None),"Identity control")
    rank,data=s.gram(rows(lambda i,j:8*(i==j)))
    need(rank==3 and data[3]==(2,2,2),"Orthogonal high-energy example")
    uniform=dict(split=[SCALE//3]*6,cuts=[])
    need(s.check(data,uniform)==(6,0),"Every link is necessary")
    # Independent orthogonal coordinates can require different numbers of links.
    rank,data=s.gram(rows(lambda i,j:(0.5,2.,8.)[i]*(i==j)))
    need(rank==3 and data[3]==(0,1,2),"Mixed orthogonal control")
    example=dict(split=[0,0,SCALE//2,0,SCALE//3,SCALE//3],cuts=[])
    need(s.check(data,example)==(3,0),"Mixed support")
    for bad in ([0]*6,[SCALE//3+1]*6,[0.]*6,[True]*6,[0]*5,[-1]*6):
        expect_failure(partial(s.primal,data,bad))
    expect_failure(partial(s.check,data,{**example,"unrelated":True}))


def inventory(proofs,ids):
    need(set(proofs)=={str(i) for i in ids},"Missing or extra case")


def report(proofs,*,test=False):
    need(isinstance(proofs,dict),"Expected a proof map")
    count=Counter()
    by_seed=[Counter() for _ in range(3)]
    rank_count=Counter()
    proxy=Counter()
    active=[]
    samples={}
    covered=planes=vectors=mass=0
    bins=0
    for index,row in enumerate(s.bank()):
        bins+=1
        rank,data=s.gram(row)
        rank_count[rank]+=1
        n=0
        if data:
            need(rank==3,"An active Gram lost rank")
            active.append(index)
            item=proofs.get(str(index))
            n,seen=s.check(data,item)
            proxy[sum(data[3]),n]+=1
            covered+=seen
            planes+=len(item["cuts"])
            vectors+=sum(len(v) for v in item["cuts"])
            mass+=sum(item["split"])
            if item["cuts"]:
                key=max(map(len,item["cuts"]))
                samples.setdefault(key,(data,item))
        count[n]+=1
        by_seed[index//5440][n]+=1
    need(bins==16320,"Source shape")
    inventory(proofs,active)
    if test:
        controls()
        bad=dict(proofs)
        bad.pop(str(active[0]))
        expect_failure(partial(inventory,bad,active))
        expect_failure(partial(inventory,{**proofs,"invalid":{}},active))
        need(bool(samples),"No dual tests")
        for data,item in samples.values():
            literal_maxima(data,max(item["cuts"],key=len))
            altered=deepcopy(item)
            altered["cuts"].pop()
            expect_failure(partial(s.check,data,altered))
            for bad in ([[0]*18],[[True]*18],[[2]*17],[],item["cuts"][-1]):
                expect_failure(partial(s.check,data,{**item,"cuts":item["cuts"]+[bad]}))
            expect_failure(partial(s.check,data,{**item,"split":[0]*6}))
    total=sum(k*v for k,v in count.items())
    def histogram(table):
        return [table[k] for k in range(7)]
    return dict(bins=bins,identity=count[0],active=len(active),source_ranks=histogram(rank_count)[:4],
                minima=histogram(count),per_draw=[histogram(c) for c in by_seed],
                column_by_minimum=[[proxy[i,j] for j in range(7)] for i in range(7)],
                tight_active=sum(proxy[i,i] for i in range(7)),
                all_links=len(active)*6,minimum_links=total,omitted_links=6*len(active)-total,
                witness_mean_mass=[mass,3*SCALE*bins],separated_masks=covered,
                multipliers=planes,integer_vectors=vectors)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("proofs",nargs="?",type=Path,default=HERE/"proofs.json.gz")
    cli.add_argument("--check",action="store_true",help="also compare every result and run controls")
    args=cli.parse_args()
    start=time.monotonic(),time.process_time()
    obj=report(s.archive.read(args.proofs),test=args.check)
    if args.check:
        need(obj==s.archive.read(HERE/"result.json"),"Different result")
    print(json.dumps(obj,sort_keys=True,indent=2))
    print("elapsed_s",time.monotonic()-start[0],"cpu_s",time.process_time()-start[1],file=sys.stderr)
