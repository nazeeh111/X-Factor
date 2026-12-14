"""Regrade every development lookup and check costs, reader identities and order."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial
from trial import grade,ensure,HERE

SAVED=HERE/"measurements"
PIN={
    "project-candidate.json":"ff38a01e621a10d173a87646d3ea5ade5d46c83f28c858dbc42b6fb5431cb282",
    "cost-0-candidate.json":"136ea6544270b5a10a28e1442beb310eca65a670ad6fb999d233a21b1e0c110d",
    "timings.json":"9f805d1ff1fa870466da63200a5055ab13d4202232d4d17f0e66dc90b30ac1fc",
    "packets.json.gz":"4c6ab73264bcfb3a39d97c57dfc5b8e2b31ec186a0dd1c1642087084ec57f9a4",
}


def check(folder):
    for name,sha in PIN.items():
        ensure(sha256((SAVED/name).read_bytes()).hexdigest()==sha,"Changed "+name)
    small=json.loads((SAVED/"project-candidate.json").read_bytes())
    s=small["by_order"]["forward"]
    ensure(small["stable"] and s["packets"]==53 and s["first"]==s["all_three"]==44
           and s["correct_empty"]==9 and not s["flags_by_packet"],"First catalogue")
    packets=trial.read(SAVED)
    costs=json.loads((SAVED/"timings.json").read_bytes())
    if folder:
        ensure(grade.dump(packets)==grade.dump(trial.read(folder)),"Changed recommendations")
    schedule=[(ds,rep,k) for ds in ("transfer","confirmation") for rep in (0,1) for k in trial.order(ds,rep)]
    for meter in [costs]+([json.loads((folder/"timings.json").read_bytes())] if folder else []):
        ensure(meter["readers"]==costs["readers"] and set(meter["readers"])==set(trial.CANDIDATES),
               "Wrong reader")
        for row,(ds,rep,key) in zip(meter["blocks"],schedule,strict=True):
            logs=row["logs"]
            ensure((row["catalogue"],row["rep"],row["reader"])==(ds,rep,key),"Unmatched block")
            ensure(len(logs)==len(packets[ds][key]) and math.isfinite(row["elapsed_s"])
                   and row["elapsed_s"]>=sum(d["wall_ns"] for d in logs)*1e-9
                   and all(type(entry[k]) is int and entry[k]>0 for entry in logs
                           for k in ("cpu_ns","wall_ns","packet_bytes")),"Missing or invalid timing")
    return packets,costs


def panel(lines,packets,meter,ds):
    data=trial.catalogue(ds)
    qs=data["questions"]
    previous=trial.tally(data,packets["previous"])
    ensure(set(packets)==set(trial.CANDIDATES),"Missing arm")
    lines.extend(["## "+("Third catalogue" if ds=="transfer" else "Second catalogue"),"",
                  "| Reader | First | Complete | Links | Groups | Empty | Unsafe | Bytes | CPU ms | Wall s | CPU ms / set |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for key in trial.CANDIDATES:
        trials=[r for r in meter["blocks"] if r["catalogue"]==ds and r["reader"]==key]
        rows=trial.tally(data,packets[key])
        counts=grade.summary(qs,rows)
        def totals(label):
            return [sum(d[label] for d in block["logs"]) for block in trials]
        cpu=median(totals("cpu_ns"))/1e6
        cost=cpu/counts["complete"] if counts["complete"] else None
        volume=totals("packet_bytes")
        ensure(volume[0]==volume[1],"Variable output size")
        values=[key,*(counts[k] for k in ("first","complete","references","matched","abstained","unsafe")),
                f"{volume[0]:,}",f"{cpu:.2f}",f"{median(totals('wall_ns'))/1e9:.3f}",
                f"{cost:.2f}" if cost else "—"]
        lines.append("| "+" | ".join(map(str,values))+" |")

    revised=trial.tally(data,packets["revision"])
    lines.extend(["","Revision against Previous. Each active question contributes once. "
                  "The last column lists positive questions or negative controls that lost credit.","",
                  "| Measure | Wins | Ties | Losses | Lost |",
                  "| --- | ---: | ---: | ---: | --- |"])
    for measure in ("first","complete","references","empty"):
        empty=measure=="empty"
        name="complete" if empty else measure
        pairs=[(x["id"],x[name]-y[name]) for x,y in zip(revised,previous,strict=True)
               if bool(x["targets"])!=empty]
        lost=[k for k,d in pairs if d<0]
        lines.append(f"| {measure} | {sum(d>0 for _,d in pairs)} | {sum(d==0 for _,d in pairs)} | "
                     f"{len(lost)} | {', '.join(lost) or '—'} |")
    lines.extend(["",f"Setup used {meter[ds][1]:.2f} child CPU and {meter[ds][0]:.2f} elapsed seconds. "
                  "Reader time excludes interpreter startup and shutdown.",""])


def report(folder=None):
    packets,meter=check(folder)
    lines=["# Ranking changes on public questions","",
           "The third catalogue has 56 positive questions, 77 references, eight groups and eight negatives. "
           "The second has 44 positives, 57 references, eleven groups and eight negatives. "
           "Empty counts correct abstentions. Cost per complete set includes all misses and negative checks. "
           "Each timing is a median of the forward and reverse reader blocks. "
           "The [protocol and limits](README.md) explain the ablations.",""]
    for ds in ("transfer","confirmation"):
        panel(lines,packets[ds],meter,ds)
    return "\n".join(lines)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--repeat",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    text=report(args.repeat)
    if args.check:
        ensure(text==(HERE/"results.md").read_text(),"Summary changed")
        print("All reader blocks and summaries agree.")
    else:
        print(text,end="")
