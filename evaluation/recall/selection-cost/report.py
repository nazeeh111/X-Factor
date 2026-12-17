"""Check every planned pair and reproduce decisions from the two rotations."""
from argparse import ArgumentParser
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
LAYOUTS = ("groups","shared")
KINDS = ("search",)*64 + ("pick",)*28 + ("literal",)*4 + ("list",)*4
ORIGINAL, SCREEN = "original","screen"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(raw):
    rows = [json.loads(line) for line in raw.splitlines()]
    check(len(rows)==802, "Wrong number of records")
    queue = iter(rows)
    runs = []
    for layout in LAYOUTS:
        setup = next(queue)
        check(setup["event"]=="setup" and setup["layout"]==layout and setup["records"]==80
              and min(setup["cpu_ns"],setup["wall_ns"])>0, "Bad setup")
        for block in range(2):
            for i in range(100)[::-1 if block else 1]:
                start,end = next(queue),next(queue)
                key = dict(layout=layout,block=block,index=i,kind=KINDS[i])
                order = [ORIGINAL,SCREEN][::-1 if (i+block)%2 else 1]
                check(start==dict(key,event="start",order=order)
                      and end["event"]=="end" and all(end[k]==v for k,v in key.items())
                      and list(end["results"])==order,"Changed schedule")
                a,b = (end["results"][k] for k in (ORIGINAL,SCREEN))
                for r in (a,b):
                    check(all(type(r[k]) is int and r[k]>=0 for k in
                              ("receipts","hashed","hashed_bytes","cpu_ns","wall_ns"))
                          and min(r["cpu_ns"],r["wall_ns"])>0, "Missing cost")
                if end["match"] is True:
                    check("error" not in a and "error" not in b and a["returned"]==b["returned"]>0,
                          "Invalid comparison")
                    if KINDS[i]=="pick":
                        expect = 3 if i<90 else 92-i
                        check(a["receipts"]==80 and b["receipts"]==expect, "Wrong count of selections")
                    elif KINDS[i] in ("literal","list"):
                        check(all(a[k]==b[k] for k in ("hashed_bytes","receipts","hashed")), "Control changed")
                runs.append(end)
    return runs


def report(rows):
    errors = sum(r["match"] is not True for r in rows)
    print(len(rows),"pairs,",errors,"failures or differences")
    for layout in LAYOUTS:
        for label in ("pick","search","literal","list","controls"):
            pairs = [r["results"] for r in rows if r["layout"]==layout and
                     (r["kind"]==label or label=="controls" and r["kind"] in ("literal","list"))]
            def total(k):
                return [sum(p[i][k] for p in pairs) for i in (ORIGINAL,SCREEN)]
            cpu,wall = total("cpu_ns"),total("wall_ns")
            costs = total("hashed_bytes")
            delta = [(p[SCREEN]["cpu_ns"]-p[ORIGINAL]["cpu_ns"])/1e6 for p in pairs]
            print(layout,label,len(pairs),"receipts",*total("receipts"),"bytes",*costs,
                  "CPU",*(round(v/1e9,5) for v in cpu),"wall",*(round(v/1e9,3) for v in wall),
                  "lower/tied/higher",sum(v<0 for v in delta),delta.count(0),sum(v>0 for v in delta),
                  "min/median/max ms",*(round(v,3) for v in (min(delta),median(delta),max(delta))))
            if label in ("pick","search"):
                print("Meets cost and equivalence criteria",
                      errors==0 and all(a>0 and b*100<=85*a for a,b in (cpu,costs)))
            if label=="controls" and cpu[1]*10>cpu[0]*11:
                print("Revisit control CPU increase above 10%")


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("log",type=Path,nargs="?")
    args = cli.parse_args()
    if args.log:
        report(inspect(args.log.read_bytes()))
    else:
        for line in (HERE/"results.sha256").read_text().splitlines():
            digest,name = line.split()
            print(name)
            raw = gzip.decompress((HERE/name).read_bytes())
            check(hashlib.sha256(raw).hexdigest()==digest,"Changed raw log")
            report(inspect(raw))
