"""Bind the nine timings to the scientific answers and conditions in trace.json."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import METHODS,need,validate

RAW=HERE/"blocks.jsonl"


def audit(path):
    measurements=[json.loads(line) for line in path.read_text().splitlines()]
    validate(measurements)
    items=json.loads((HERE/"trace.json").read_bytes())["attempts"]

    def statement(n,position):
        row=items[n-3]["check"]
        return dict(attempt=position,state="current",statement=row["verified_claim"],
                    assumptions=row.get("assumptions",[]))

    initial=[statement(n,n-2) for n in (3,4,5,6)]
    middle=initial[:2]+[dict(attempt=3,state="unresolved",statement=None,assumptions=[]),
                        dict(initial[-1],state="blocked")]
    for r in measurements:
        need(r["initial"]==initial,"Wrong initial claims")
        previous=initial[:2] if r["method"]=="fresh" else middle
        if r["method"]!="fresh":
            need(r["intermediate"]==middle,"Withdrawal or blocked assumption lost")
        final=previous+[statement(n,len(previous)+i+1) for i,n in enumerate((7,8))]
        need(r["final"]==final,"Different derived quantities or conditions")
    for method in METHODS:
        rows=[r for r in measurements if r["method"]==method]
        print(method,"correction checks",rows[0]["checks"],"proposals",rows[0]["proposals"])
        for step in ("setup","correction","total"):
            print(step,"CPU and elapsed seconds",
                  *(round(median(r[step][k] for r in rows),3) for k in ("cpu_s","elapsed_s")))
    for other in METHODS[1:]:
        for step in ("correction","total"):
            def pairs(field):
                a,b=([r[step][field] for r in measurements if r["method"]==mode] for mode in ("selective",other))
                return sum(x<y for x,y in zip(a,b,strict=True))
            print("Selective lower than",other,step,pairs("cpu_s"),pairs("elapsed_s"))
    print("Charged process CPU seconds",round(sum(r["total"]["cpu_s"] for r in measurements),3))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("path",type=Path,nargs="?",default=RAW)
    args=parser.parse_args()
    if args.path==RAW:
        need(sha256(RAW.read_bytes()).hexdigest()=="a28dc7a83f35bff6b66851cdc17f2fa06213b34c33e4ef0a991c0a1c342eb09c","Changed measurement file")
    audit(args.path)
