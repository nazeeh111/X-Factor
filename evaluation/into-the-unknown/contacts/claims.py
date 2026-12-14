"""Trusted, claim-scoped verifier for the continuity experiment."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check
import support as s
from support import HERE, need

OBJECTIVE = ("How many cross-copy residual links do the stored allocations and the smallest "
             "feasible supports need? Apply the requested FFT accounting convention and test capacity.")
P3 = "3f3ce49473b8d8d456e1aa13598e33ea7ed0ff24844c10a9a1ec72991da83a17"
WITNESS = "da9e64f3aeded1cfe67d76b8b7fe7558e79824bbe7acb2a068eba4c130a2b23b"
GRID = "30 separately optimized 32 by 17 arrays, penalty 11/5, tolerance 1/8 and owner floor 1/3"
COST = "Counting one slot per positive cross-copy weight on the requested grid."
COPY = "Expand by conjugate reflection of interior columns only."
STORED = "Count one entry per stored half-spectrum position."


def split_totals():
    rows=s.archive.read(HERE/"proofs.json.gz")
    measured=check.report(rows)
    counts={int(k):sum(x>0 for x in item["split"]) for k,item in rows.items()}
    need(sum(counts.values())==measured["minimum_links"],"Support accounting")
    return counts


def mass_totals():
    path=s.archive.PROPOSAL/"logs/directed/results/witness.npz"
    need(sha256(path.read_bytes()).hexdigest()==WITNESS,"Changed mass allocation")
    weights=s.archive.matrices(path,"mass",3,real=True)
    counts={}
    for index,(row,w) in enumerate(zip(s.bank(),weights,strict=True)):
        _,data=s.gram(row)
        if data is None:
            need(w.flat==(1,0,0,0,1,0,0,0,1),"Expected identity")
            continue
        C,p=s.exact.rational_mass(w)
        need(all(3*C[i][i]>=p and sum(r[i] for r in C)==p for i in range(3)),
             "Invalid normalized column")
        need(s.exact.principal(s.exact.matrices(*data[:2],C,p)[0])[0],"Infeasible allocation")
        counts[index]=sum(C[b][i]>0 for b,i in s.LINKS)
    return counts


def statement(key,all_bins,edges):
    return f"{key} on {GRID}. Links {all_bins}, including {edges} in columns 0 and 16."


def parse(key,claims):
    values=[]
    for row in claims:
        match=re.search(r"Links (\d+), including (\d+)",row["verified_claim"])
        if match and row["status"]=="partial":
            total,edge=map(int,match.groups())
            if 0<=edge<=total and row["verified_claim"]==statement(key,total,edge):
                values.append((total,edge))
    need(len(values)==1,"Wrong or missing proof")
    return values[0]


def counts_statement(layout,minimum,dense):
    return (f"On the {layout} grid the minimum is {minimum} slots. "
            f"The stored allocation uses {dense}. The difference is {dense-minimum}.")


def same(item,value):
    need(type(item) is type(value) and json.dumps(item,sort_keys=True)==json.dumps(value,sort_keys=True),
         "Certificate does not match this statement")


def verify(packet):
    objective=packet["objective"]
    need(objective==OBJECTIVE or sha256(objective.encode()).hexdigest()==P3,"Unrecognized task")
    item=packet["response"]["certificate"]
    key=item["evidence_group"]
    claims=list(packet.get("premises",{}).values())
    if key in ("minimum","mass"):
        need(not claims,"Unexpected premise")
        totals=(split_totals if key=="minimum" else mass_totals)()
        total=sum(totals.values())
        edges=sum(v for k,v in totals.items() if k%17 in (0,16))
        same(item,dict(evidence_group=key,total=total,edges=edges))
        return dict(status="partial",verified_claim=statement(key,total,edges),
                    detail="Exact support and dual signs." if key=="minimum" else
                           "Exact dyadic weights after normalizing each column.")
    if key=="layout":
        need(len(claims)==2,"Need both counts")
        layout=s.archive.read(HERE/"layout.json")
        need(layout in ("stored","expanded"),"Unknown layout")
        def slots(which):
            total,edge=parse(which,claims)
            return total if layout=="stored" else 2*total-edge
        a,b=slots("minimum"),slots("mass")
        same(item,dict(evidence_group=key,grid=layout,needed=a,used=b,reduction=b-a))
        return dict(status="conditional",verified_claim=counts_statement(layout,a,b),
                    assumptions=[COST,STORED if layout=="stored" else COPY],
                    detail="The two edge columns appear exactly once.")
    if key=="capacity":
        need(len(claims)==1 and claims[0]["status"]=="conditional","Need one comparison")
        layout=item["grid"]
        need(layout in ("stored","expanded"),"Unknown grid")
        a,b=item["needed"],item["used"]
        need(type(a) is type(b) is int and 0<=a<=b,"Expected exact slot counts")
        same(claims[0]["verified_claim"],counts_statement(layout,a,b))
        conditions=[COST,STORED if layout=="stored" else COPY]
        same(claims[0]["assumptions"],conditions)
        limit=s.archive.read(HERE/"capacity.json")
        need(type(limit) is int and limit>=0,"Invalid capacity")
        same(item,dict(evidence_group=key,grid=layout,needed=a,used=b,limit=limit,
                       sufficient=a<=limit))
        label="suffice" if a<=limit else "are insufficient"
        return dict(status="conditional",verified_claim=f"{limit} slots {label} for minimum support on the {layout} grid.",
                    assumptions=conditions+["No compression or reuse across coordinates."],
                    detail="Compare the certified minimum with the simultaneous slot limit.")
    raise ValueError("Unknown assertion")


if __name__=="__main__":
    try:
        result=verify(json.load(sys.stdin))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,ArithmeticError) as exc:
        result=dict(status="unresolved",detail=str(exc))
    print(json.dumps(result))
