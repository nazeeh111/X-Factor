"""Separate packet size, confirmation scope and recheck scope using the same measured reads."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from report import ARMS, need, report, timing, verify


def validate(data, preview=False):
    rows = verify(data, preview=preview)
    for record in rows.values():
        if "error" in record:
            continue
        a,b = (record["result"][key] for key in ("requested","deferred"))
        alt = a["comparison_read"]
        need(type(alt["bytes"]) is int and alt["bytes"]>0,"Missing opposite read")
        timing(alt)
        for k in ("cpu_s","wall_s"):
            need(a[k]+b[k]+alt[k] <= record["cost"][k]+.000003, "Diagnostic cost lost")
        for r in (a,b):
            m = r["components"]
            expected = {"trace", "start" if record["arm"]=="fresh" and r is a else "retest"}
            if r["added"]:
                expected.update({"next","submit"})
            if r["added"]>1:
                expected.update({"expanded","change"})
            need(set(m)==expected and all(type(v) is int and v>0 for v in m.values())
                 and sum(m.values())-m.get("expanded",0)==r["returned_bytes"], "Incorrect traffic")
    return rows


def decompose(rows):
    report(rows)
    if any("error" in r for r in rows.values()):
        return
    charges = {}
    for arm in ARMS:
        jobs = [r for r in rows.values() if r["arm"]==arm]
        req = [r["result"]["requested"] for r in jobs]
        c = Counter()
        for r in req:
            c.update(r["components"])
        other = sum(r["comparison_read"]["bytes"] for r in req)
        measured = sum(r["returned_bytes"] for r in req)
        print(arm,"requested bytes",dict(c),"other final read",other)
        print(arm,"full assignment cost including opposite reads",
              *(round(sum(r["cost"][k] for r in jobs),5) for k in ("cpu_s","wall_s")))
        for view in ("selected","both scoped","both full"):
            use_other = (view=="both scoped" and arm!="target") or (view=="both full" and arm=="target")
            value = measured + (other-c["trace"] if use_other else 0)
            charges[view,"changes",arm] = value
            charges[view,"full",arm] = value+c["expanded"]-c["change"]
    print("Confirmation | transport | Whole | Target | Fresh | percent saved vs Whole")
    for view in ("selected","both scoped","both full"):
        for packets in ("changes","full"):
            base,focus,fresh = (charges[view,packets,arm] for arm in ARMS)
            print(view,packets,base,focus,fresh,round(100*(base-focus)/base,2),sep=" | ")


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path,nargs="?",default=HERE/"wire.jsonl")
    args=parser.parse_args()
    decompose(validate([json.loads(s) for s in args.file.read_bytes().splitlines()]))
