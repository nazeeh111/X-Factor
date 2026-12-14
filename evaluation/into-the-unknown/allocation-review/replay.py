"""Replay the independent exact certificate with Python's standard library.

This driver is separate from the frozen review. Recover the common-contrast
grid point by integer bisection, without the review's floating first guess.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from struct import iter_unpack
import sys
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
PROPOSAL=HERE.parent/"proposal"
sys.path[:0]=[str(HERE),str(PROPOSAL/"code")]
import exact
from direct_report import SQUARE, raw_array, sources
from audit import need, read


class Matrix(NamedTuple):
    shape: tuple
    flat: tuple


def matrices(bank, key, cols, *, real=False):
    shape=(*SQUARE[:3],3,cols)
    raw=raw_array(bank,key,shape,"<f8" if real else "<c16")
    for row in iter_unpack("<"+("d" if real else "dd")*(3*cols),raw):
        need(all(map(isfinite,row)),"Non-finite coefficient")
        values=row if real else tuple(complex(x,y) for x,y in zip(row[::2],row[1::2]))
        yield Matrix((3,cols),values)


def candidates(grams,rows,multipliers):
    grid=exact.N
    for i,price in enumerate(multipliers):
        if not price:
            yield 1
            continue
        base,S=exact.terms(*(exact.dyadics(grams[i]) if rows is None else exact.from_rows(rows[i])))
        lo,hi=0,grid
        while hi-lo>1:
            mid=(hi+lo)//2
            if exact.symmetric(base,S,mid,grid):
                lo=mid
            else:
                hi=mid
        yield lo/grid


def pins():
    for record in (HERE/"frozen.sha256").read_text().splitlines():
        checksum,name=record.split("  ")
        need(sha256((HERE/name).read_bytes()).hexdigest()==checksum,"Changed independent review")
    checks=read(PROPOSAL/"sha256.json")
    base=PROPOSAL/"logs/directed"
    for k in ("data.json","grams.npz","coefficients.npz","results/witness.npz"):
        path=base/k
        need(sha256(path.read_bytes()).hexdigest()==checks[str(path.relative_to(PROPOSAL))],
             "Changed "+k)
    return base


def run(source):
    base=pins()
    witness=base/"results/witness.npz"
    grams=list(matrices(base/"grams.npz","grams",3))
    mass=list(matrices(witness,"mass",3,real=True))
    prices=[v for v, in iter_unpack("<d",raw_array(witness,"mu",SQUARE[:3]))]
    rows=None
    label="source" if source else "gram"
    if source:
        need(sources(base)==30,"Incomplete source rows")
        rows=list(matrices(base/"coefficients.npz","rows",8))
    for gram,w,p in zip(grams,mass,prices,strict=True):
        g=gram.flat
        need(all(g[3*i+j]==g[3*j+i].conjugate() for i in range(3) for j in range(3)),
             "Non-Hermitian Gram")
        need(isfinite(p) and p>=0 and all(0<=x<=1 for x in w.flat)
             and all(abs(sum(w.flat[i::3])-1)<1e-14 for i in range(3)),"Invalid witness")
        if p==0:
            need(w.flat==(1,0,0,0,1,0,0,0,1),"Changed identity")
    guess=list(candidates(grams,rows,prices))
    measured=exact.exact(grams,mass,prices,guess,rows)
    expected=read(HERE/f"exact-{label}.json")
    expected.pop("cpu_s")
    for k in measured.keys()|expected.keys():
        need(json.loads(json.dumps(measured[k]))==expected[k],f"Changed {label} certificate: {k}")
    print(label,measured["identity"],"identity optima,",measured["strict_common_wins"],
          "wins, gap bounds",measured["gap_ceiling_1e14"],"in units of 1e-14",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--gram",action="store_true",help="Audit the rounded matrix diagnostic separately")
    args=parser.parse_args()
    run(not args.gram)
