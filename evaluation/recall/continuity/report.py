"""Grade all sealed evidence packets, both independent keys and the complete time log."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path
from statistics import median
import gzip
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import trial
from grade import assess,catalogue,dump,ensure,summary

BANK=HERE/"measurements"
SEALS={
 "cases/SHA256SUMS":"f62e4f73ebcec594a1702befe736c2c0b7c1b0d2459479f6a7117122772a76d7",
 "review/predictions.json":"5c6af67ab5895b368c611f1792a8959be34aa96dc23ecfa69e790698975a1b04",
 "measurements/timings.json":"30a90ff47ab3971754ea18e0606099cc27f314b49cd0c7852e9da9d7274fbf71",
 "measurements/packets.json.gz":"1b3c667d6aa6791319a21c3375468ca0d25f937d94912aec62b50d76f4d1e656",
}
METHODS=("revision","previous","lexical","qualified")
ORDER=("0132","1203","2310","3021")


def read(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)


def inputs():
    for name,h in SEALS.items():
        ensure(sha256((HERE/name).read_bytes()).hexdigest()==h,"Changed inputs "+name)
    for line in (HERE/"cases/SHA256SUMS").read_text().splitlines():
        h,name=line.split("  ")
        ensure(sha256((HERE/"cases"/name).read_bytes()).hexdigest()==h,"Changed case")
    data=read(HERE/"cases/catalogue.json")
    trial.shape(data)
    author=data["questions"]
    reader=read(HERE/"review/predictions.json")
    ensure(len(author)==len(reader)==100,"Wrong bank")
    alternate=[dict(q,targets=reader[q["id"]]["targets"]) for q in author]
    ensure(all(sorted(q["targets"])==sorted(r["targets"]) for q,r in zip(author,alternate)),
           "Independent key changed")
    statuses={}
    for run in data["runs"]:
        for attempt in run["attempts"]:
            change=attempt.get("updated")
            if change:
                kind="withdrawn" if change["status"]=="unresolved" else "reassessed"
            else:
                kind=attempt["check"]["status"]
            statuses[attempt["id"]]=kind
    return author,alternate,catalogue(data),statuses


def scores(qs,packets,key,types):
    rows=[]
    for q,packet in zip(qs,packets,strict=True):
        hit=assess(q,packet,key)
        hit["exact"]=hit["complete"] and set(hit["observed"])==set(q["targets"])
        hit["kinds"]=sorted({types[name] for name in q["targets"]})
        if not q["targets"]:
            hit["negative"]="private" if "private" in q["justification"].casefold() else "absent"
        rows.append(hit)
    return rows


def measure(qs,grades,path):
    data=read(path/"timings.json")
    pins=read(HERE/"pins.json")
    ensure(data["dry"] is False and data["readers"]==pins,"Unregistered test")
    for name,h in pins["sources"].items():
        ensure(sha256((HERE.parent/name).read_bytes()).hexdigest()==h,"Changed design "+name)
    runs=data["runs"]
    order=[(i,trial.METHODS[int(k)]) for i,block in enumerate(ORDER) for k in block]+[(4,"parity")]
    ensure([(r["rep"],r["method"]) for r in runs]==order,"Wrong reader sequence")
    metrics={m:[] for m in (*METHODS,"parity")}
    sizes={}
    for row in runs:
        tag=row["method"]
        method="revision" if tag=="parity" else tag
        ensure(summary(qs,grades[method])==row["summary"],"Score mismatch")
        logs=row["logs"]
        ensure(len(logs)==100 and all(type(v[k]) is int and v[k]>0 for v in logs
                                      for k in ("wall_ns","cpu_ns","packet_bytes")),"Missing costs")
        bytecounts=[v["packet_bytes"] for v in logs]
        ensure(sizes.setdefault(method,bytecounts)==bytecounts,"Length changed on replay")
        elapsed=row["elapsed_s"]
        wall=sum(v["wall_ns"] for v in logs)*1e-9
        ensure(isfinite(elapsed) and elapsed>=wall,"Invalid elapsed time")
        metrics[tag].append((sum(v["cpu_ns"] for v in logs)*1e-6,wall,elapsed,sum(bytecounts)))
    ensure(len(data["preparation"])==2 and all(0<x<float("inf") for x in data["preparation"]),"Preparation")
    return data["preparation"],metrics


def fraction(num,den):
    return f"{num}/{den}"


def contrast(a,b,metric):
    wins=losses=0
    for x,y in zip(a,b,strict=True):
        ensure(x["id"]==y["id"],"Unpaired questions")
        wins+=int(x[metric]>y[metric])
        losses+=int(x[metric]<y[metric])
    return f"{wins}/{len(a)-wins-losses}/{losses}"


def table(out,header,rows):
    def entry(cells):
        ensure(len(cells)==len(header),"Column count")
        out.append("| "+" | ".join(map(str,cells))+" |")
    entry(header)
    entry(["---"]+["---:"]*(len(header)-1))
    for cells in rows:
        entry(cells)
    out.append("")


def results(path):
    qs,alternate,key,types=inputs()
    packets=read(path/"packets.json.gz")
    ensure(set(packets)==set(METHODS) and dump(packets)==dump(read(BANK/"packets.json.gz")),
           "Different recommendations on replay")
    grades={m:scores(qs,p,key,types) for m,p in packets.items()}
    ensure(all(grades[m]==scores(alternate,p,key,types) for m,p in packets.items()),"Different scoring")
    timing=measure(qs,grades,path)
    return qs,grades,timing


def report():
    qs,grades,(prep,timing)=results(BANK)
    counts={method:summary(qs,values) for method,values in grades.items()}
    positive={m:[r for r in rows if r["targets"]] for m,rows in grades.items()}
    empty={m:[r for r in rows if not r["targets"]] for m,rows in grades.items()}
    ensure(Counter(r["negative"] for r in empty["revision"])=={"absent":15,"private":10},"Negative mix")
    def total(rows,name):
        return sum(r[name] for r in rows)
    def outcome(rows,attr):
        return fraction(total(rows,attr),len(rows))
    out=["# Four readers, 100 new questions","",
         "Both independent keys produced the same grades for every query. Complete means "
         "every target with the required provenance appears in the packet. Exact additionally "
         "excludes irrelevant leads. Links count individual target references. Delivered counts "
         "all links including misses. A note pair requires both complete sets. Unsafe counts "
         "contaminated or invalid packets, regardless of whether they contain a hit.",""]
    table(out,["Reader","First /75","Complete /75","Exact /75","Hits /110","Delivered","Note pairs /10","Unsafe /100"],
          [[m,counts[m]["first"],counts[m]["complete"],total(positive[m],"exact"),counts[m]["references"],
            sum(len(r["observed"]) for r in grades[m]),counts[m]["matched"],counts[m]["unsafe"]] for m in METHODS])
    out.extend(["## Cases that need a correction, diagnostic or no result","",
                "Positive columns count complete questions that require at least one record of the "
                "indicated kind. They can overlap. Diagnostic means a checker failure without a "
                "subsequent change. Private and absent count correct empty packets. A private query "
                "answered with an unrelated shared result loses credit even if no private material appeared.",""])
    special=("withdrawn","reassessed","unresolved","conditional")
    table(out,["Reader","Withdrawals","Reassessed","Diagnostic","Conditional","Multi-record","Private","Absent"],
          [[m,*(outcome([r for r in positive[m] if kind in r["kinds"]],"complete") for kind in special),
              outcome([r for r in positive[m] if len(r["targets"])>1],"complete"),
              *(outcome([r for r in empty[m] if r["negative"]==x],"complete") for x in ("private","absent"))]
           for m in METHODS])
    out.extend(["## Matched changes","",
                "Each cell shows wins / ties / losses for the first reader listed. First, complete "
                "and exact use the same 75 positives. Abstention uses the same 25 negatives.",""])
    table(out,["Pair","First","Complete","Exact","Abstention"],
          [[a+" vs "+b,*(contrast(positive[a],positive[b],k) for k in ("first","complete","exact")),
            contrast(empty[a],empty[b],"complete")] for a,b in combinations(METHODS,2)])
    domains=sorted({q["domain"] for q in qs})
    for omit in (False,True):
        out.extend(["## "+("Leaving one field out" if omit else "Each field separately"),"",
                    "Cells give complete positive sets / correct empty packets. Denominators are "
                    +("60 / 20." if omit else "15 / 5."),""])
        def part(m,d):
            return "/".join(str(total([r for r in sample[m] if (r["domain"]==d)!=omit],"complete"))
                            for sample in (positive,empty))
        table(out,["Excluded" if omit else "Field",*METHODS],[[d,*(part(m,d) for m in METHODS)] for d in domains])



    out.extend(["## Time and delivered bytes","",
                "Medians across four rotations of all 100 queries. CPU and lookup time cover the reader "
                "function. Elapsed includes process startup, input and output. Bytes normalize only the "
                "random store prefix before mapping locator IDs. Denominators include every query and "
                "its cost, even when the answer was absent. Cost per success uses complete positive sets.",""])
    rows=[]
    for m in METHODS:
        cpu,wall,elapsed,size=(median(col) for col in zip(*timing[m]))
        hits=counts[m]["complete"]
        rows.append([m,f"{cpu:.2f}",f"{wall:.3f}",f"{elapsed:.3f}",int(size),
                     f"{cpu/hits:.2f}" if hits else "undefined",f"{size/hits:.1f}" if hits else "undefined"])
    table(out,["Reader","CPU ms","Lookup s","Elapsed s","Bytes","CPU ms / complete","Bytes / complete"],rows)
    p,w,e,b=timing["parity"][0]
    out.extend([f"Preparation used {prep[0]:.3f} elapsed seconds and {prep[1]:.3f} child CPU seconds. "
                f"The separate full-runtime parity pass used {p:.2f} CPU ms, {w:.3f} lookup seconds "
                f"and {e:.3f} elapsed seconds, delivering {b} bytes. These calls use no inference.",""])
    out.extend(["## Differences worth inspecting","",
                "Question IDs identify the exact entries in [the released catalogue](cases/catalogue.json).",""])
    for m,ref in (("revision","previous"),("qualified","revision")):
        for statistic in ("first","complete","exact"):
            for winning in (True,False):
                ids=[r["id"] for r,t in zip(positive[m],positive[ref],strict=True)
                     if r[statistic]!=t[statistic] and r[statistic]==winning]
                if ids:
                    out.append(f"* {m} {'gains' if winning else 'loses'} {len(ids)} {statistic} against "
                               +ref+" on "+", ".join("`"+i+"`" for i in ids)+".")
    return "\n".join(out)+"\n"


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--repeat",type=Path)
    args=parser.parse_args()
    result=report()
    if args.check:
        ensure(result==(HERE/"results.md").read_text(),"Different results")
        print("Both keys, rotated reader scores, denominators and costs agree.")
    else:
        print(result,end="")
    if args.repeat:
        results(args.repeat)
        print("The complete replay returned identical packets and scores.")
