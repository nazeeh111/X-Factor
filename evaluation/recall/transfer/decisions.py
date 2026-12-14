"""Independent accounting, loss controls and post hoc diagnostics for the 288 calls."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
from statistics import median
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import choose
from grade import catalogue,ensure
from report import questions,read,HISTORICAL

RECEIPTS=HERE/"measurements/decisions.jsonl"
PINS={"choice.cpp":"078d7b51dbb1f21eab73170a230a3f3145ff4c8a41f09f45836d4ebede42ddb3",
      "choose.py":"0138895b8aad62378555c12b655eeb11c592c40488abd5ffc4418b4f88ea9a05",
      "grade.py":"a06b8e1414e1090d70a3ca69ed1eb2952990c79010b847f63a6c77d7c4100ca4",
      "measurements/decisions.jsonl":"dd812a9f973631e0189496813ca0a6ccce5f940be7601909211c2277b93efbae"}


def load():
    for name,value in PINS.items():
        ensure(sha256((HERE/name).read_bytes()).hexdigest()==value,"Changed "+name)
    source=read(HERE/"cases/catalogue.json")
    qs,second,_=questions()
    ensure(source["questions"]==qs and len(second)==64,"Wrong catalogue")
    old=HERE/"measurements"
    packets=read(old/"packets.json",HISTORICAL["packets.json"])
    timing=read(old/"times.json",HISTORICAL["times.json"])
    jobs=choose.design(source,packets)
    records=choose.checked(jobs,RECEIPTS)
    ensure(len(records)==len(jobs)==288 and all(choose.decode(r)[0] is not None and
           r["wall"]>0 and r["cpu"]>0 for r in records),"Missing or invalid inference")
    choose.controls(jobs,source,packets)
    scored=choose.replay(source,packets,records)
    ensure(scored==choose.replay(dict(source,questions=second),packets,records),"Different second key")
    return source,packets,timing,records,scored


def aggregate(records):
    cells=defaultdict(dict)
    for r in records:
        p=r["plan"]
        order=p["order"]
        logits=list(map(float,r["raw"].split()[1:]))
        cell=cells[p["reader"],p["id"]]
        ensure(sorted(order)==[0,1,2,3] and order[0] not in cell,"Repeated or incomplete order")
        cell[order[0]]=[logits[order.index(k)] for k in range(4)]
    ensure(len(cells)==72 and all(len(v)==4 for v in cells.values()),"Wrong cell count")
    return {id:[fsum(items)/4 for items in zip(*rotations.values())] for id,rotations in cells.items()}


def results():
    source,packets,timing,records,scored=load()
    score=choose.report(scored)
    costs={}
    sample=list(choose.subset(source["questions"]))
    for arm in choose.ARMS:
        blocks=[row for row in timing["measurements"] if row["label"]==arm]
        ensure(len(blocks)==4,"Incomplete reader costs")
        costs[arm]=[median(sum(b["logs"][i][k] for i in sample) for b in blocks)
                    for k in ("cpu_ns","wall_ns","packet_bytes")]
    lines=["# Local lead selection on 24 questions","",
        "Every lead and abstention rotated over all four labels, with explicit unavailable options "
        "in short packets. First means the unmodified reader's first lead, or abstention if empty. "
        "All four means the model got the question right in every ordering. Gains and losses use these "
        "two paired outcomes. Fixed A always selects the first displayed option.","",
        "| Reader | Type | First | All four | Gains | Losses | Correct calls | Fixed A | Abstentions | Unavailable |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm in choose.ARMS:
        for type_ in ("positive","negative"):
            r=score[arm][type_]
            n=r["questions"]
            lines.append(f"| {arm} | {type_} | {r['first']}/{n} | {r['all_four']}/{n} | "
                         f"{r['gains']} | {r['losses']} | {r['selected']}/{4*n} | {r['fixed_a']}/{4*n} | "
                         f"{r['abstained']} | {r['blank']} |")
    lines.extend(["","## All decisions","",
        "Letters count the selected positions. Changed counts questions with different choices after "
        "undoing the rotation. Each receipt covers an isolated process including loading the model. "
        "All calls exited normally with valid logits and met the deadline.","",
        "| Reader | A/B/C/D | Changed | Hits | Tokens | CPU s | Elapsed s | CPU s / hit | Tokens / hit |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for arm in choose.ARMS:
        r=score[arm]
        order="/".join(str(r["labels"].get(k,0)) for k in "ABCD")
        lines.append(f"| {arm} | {order} | {r['disagreement']}/24 | {r['correct']}/96 | "
                     f"{r['input_tokens']} | {r['cpu']:.3f} | {r['wall']:.3f} | "
                     f"{r['cpu_per_correct']:.2f} | {r['tokens_per_correct']:.1f} |")
    letters=Counter(d["letter"] for rows in scored.values() for d in rows)
    total=sum(r["correct"] for r in score.values())
    tokens=sum(r["input_tokens"] for r in score.values())
    lines+=["",f"Across 288 calls, {letters['A']} selected A. There were {total} correct decisions, "
            f"{tokens} input tokens, {fsum(r['cpu'] for r in records):.3f} process CPU seconds "
            f"and {fsum(r['wall'] for r in records):.3f} elapsed seconds. The classifier reads one "
            "next-token distribution per input. No continuation is generated.","",
            "The following lookup costs precede the model calls. They sum the same 24 questions once "
            "per reader, then take the median of the four retrieval blocks. They exclude solver runs, "
            "inference, startup, authoring and review.","",
            "| Reader | Lookup CPU ms | Lookup elapsed ms | Normalized bytes |",
            "| --- | ---: | ---: | ---: |"]
    for arm,(cpu,elapsed,size) in costs.items():
        lines.append(f"| {arm} | {cpu/1e6:.2f} | {elapsed/1e6:.2f} | {int(size)} |")
    lines+=["","## Post-run diagnosis","",
           "Average each option's raw logit across the four presentations after undoing the rotations. "
           "This cancels an additive label offset. Ties use the original order. All four calls are "
           "required and charged. These outcomes are exploratory on the same 24 questions.","",
           "| Reader | First | Averaged | Gains | Losses | Unavailable | CPU s / hit | Tokens / hit |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    logits=aggregate(records)
    key=catalogue(source)
    for arm in choose.ARMS:
        pairs=[]
        missing=0
        for i in sample:
            q=source["questions"][i]
            leads=packets[arm][i]
            values=logits[arm,q["id"]]
            best=max(range(4),key=values.__getitem__)
            good=choose.correctness(q,leads,key)
            pairs.append((good[0] if leads else good[3],good[best]))
            missing+=len(leads)<=best<3
        baseline=sum(x for x,y in pairs)
        hits=sum(y for x,y in pairs)
        gains=sum(y and not x for x,y in pairs)
        losses=sum(x and not y for x,y in pairs)
        cpu=f"{score[arm]['cpu']/hits:.1f}" if hits else "undefined"
        tok=f"{score[arm]['input_tokens']/hits:.1f}" if hits else "undefined"
        lines.append(f"| {arm} | {baseline}/24 | {hits}/24 | {gains} | {losses} | {missing} | {cpu} | {tok} |")
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    text=results()
    output=HERE/"decisions.md"
    if args.check:
        ensure(text==output.read_text(),"Changed decision report")
        print("All 288 calls verified against both keys.")
    else:
        print(text,end="")
