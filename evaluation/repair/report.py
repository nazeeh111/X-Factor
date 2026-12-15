"""Check scientific and cost receipts and regenerate the registered comparison."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import ADDED, MISSING, RESTORED
from continue_timing import PREFIX, schedule
from controls import ground
from experiment import encoded, require
from measure import FIELDS, MODES, characterize, inputs

PINS = {
    "timing": "2518f544b5f24a7570519cf4e1dac7bd5a7b067aa1e4101ffc36cee6549cd2d7",
    "supplement": "e93998f8bc4a3de0c9ef176d6f060ba8d2d3c007ce92a3bcc76d378a3bade060",
    "sequences": "a865b85bf14d643c7d8faee6a7b9bfe18074e55585f29d84105b707948574e81",
    "audit": "1774e7142e94ba3f4bdf950221cd8b742c483a7899d756e29f87029088872390",
}
TIMES = ("cpu_s","wall_s")
VOLUME = ("commands","submitted_bytes","returned_bytes","stored_bytes")
ORDERS = (["11"], ["10","11"], ["01","11"], ["missing","11"])


def records(name):
    raw = (HERE/(name+".jsonl")).read_bytes()
    require(sha256(raw).hexdigest()==PINS[name], "Changed archived "+name)
    if name=="timing":
        require(sha256(b"".join(raw.splitlines(keepends=True)[:21])).hexdigest()==PREFIX, "Wrong prefix")
    return [json.loads(row) for row in raw.splitlines()]


def same(actual, expected):
    require(encoded(actual)==encoded(expected), f"Expected {expected}, observed {actual}")


def accounting(cost, commands=None):
    for t in TIMES:
        value = cost[t]
        require(type(value) in (float,int) and math.isfinite(value) and value>0, "Invalid time")
    if commands is not None:
        same(cost["commands"],commands)
        require(all(type(cost[k]) is int and cost[k]>0 for k in VOLUME), "Invalid counts")


def digest(key, version):
    return sha256(encoded(key[version])).hexdigest()


def expected_checks(field, mode):
    # Both independent calculations change two early values. No descendant of
    # either can reuse the old certificate, even if its final number is stable.
    if mode=="fresh":
        return []
    return RESTORED[field]+[4,5]+(list(range(7,14 if field=="engineering" else 10)) if mode=="all" else [])


def grade(row, order, key, failed=False):
    if failed:
        same(row,dict(order,ok=False,error="HostRestart",cost=None))
        return
    same({k:v for k,v in row.items() if k not in ("cost","result")},dict(order,ok=True))
    accounting(row["cost"])
    result = row["result"]
    if order["kind"]=="direct":
        accounting(result["totals"])
        same(sorted(result["by_version"]),["00","11"])
        for entry in result["by_version"].values():
            accounting(entry)
        for k in TIMES:
            require(sum(v[k] for v in result["by_version"].values()) <= result["totals"][k]+2e-6
                    and result["totals"][k] <= row["cost"][k]+2e-6, "Direct cost mismatch")
        return
    field, mode = order["field"], order["mode"]
    new = 20 if mode=="fresh" else ADDED[field]
    checks = expected_checks(field,mode)
    a,b = result["initial"],result["correction"]
    accounting(a,24)
    accounting(b,new+4)
    for k in TIMES:
        require(a[k]+b[k] <= row["cost"][k]+2e-6, "Incomplete timer")
    same(result,dict(initial=a,correction=b,field=field,mode=mode,version="11",first_digest=digest(key,"00"),
                     digest=digest(key,"11"),rechecked=checks,new=new,reused=20-new,calls=new+len(checks),
                     whole_calls=20+new+len(checks),whole_cpu=round(a["cpu_s"]+b["cpu_s"],6),
                     whole_wall=round(a["wall_s"]+b["wall_s"],6)))


def check_controls(bank, keys):
    rows = iter(records("sequences"))
    views = []
    for field,audit in zip(FIELDS,records("audit"),strict=True):
        case,key = bank[field],keys[field]
        nodes = case["nodes"]
        first,second = (v["group"] for v in case["revisions"])
        properties = characterize(case,key)
        edges = properties["edges"]
        row = next(rows)
        accounting(row.pop("cost"))
        same(row,dict(field=field,kind="controls",ok=True,
                      result=dict(properties,positive=80,negative=4*(20*8+4*edges))))
        missing = {str(j):["observations/"+first+".json"] for j,n in enumerate(nodes,1) if n["group"]==first}
        accounting(audit.pop("cost"))
        same(audit,dict(field=field,added=ADDED[field],links=edges,digest=digest(key,"11"),missing=missing,
                        independent=[4,*range(7,14 if field=="engineering" else 10)],
                        rechecked=[4,5],repaired=RESTORED[field]))
        for order in ORDERS:
            step = next(rows)
            accounting(step.pop("cost"))
            res = step.pop("result")
            same(step,dict(field=field,kind="sequence",ok=True,order=order))
            same([res["field"],res["order"]],[field,order])
            accounting(res["cost"])
            for index,(code,event) in enumerate(zip(order,res["steps"],strict=True)):
                if code=="missing":
                    same(event,dict(step=code,rechecked=[4,5],pending=12 if field=="engineering" else 16,
                                    unavailable=MISSING[field]))
                    continue
                if order in (["11"],["missing","11"]):
                    checks = RESTORED[field] if index else expected_checks(field,"selective")
                    added = ADDED[field]
                else:
                    checks = RESTORED[field] if (order[0]=="10") != bool(index) else [4,5]
                    added = 9 if field=="engineering" else 13
                same(event,dict(step=code,digest=digest(key,code),added=added,rechecked=checks))
            altered = {"01":[second], "10":[first]}.get(order[0],[first,second])
            states,groups,invalid = ground(nodes,altered)
            v = res["views"]
            same(v["states"],Counter(states.values()))
            same([v["direct"],v["edges"]],[len(groups),sum(map(len,invalid.values()))])
            same(v["full_omitted"],[j for j in groups if j in invalid or
                                    (order[0]=="missing" and str(j) in missing)])
            for label in ("full","compact"):
                accounting(v[label])
                for k in ("bytes","tokens"):
                    require(type(v[label][k]) is int and v[label][k]>0,"Missing count")
            if order==["11"]:
                views.append(v)
    require(next(rows,None) is None,"Extraneous sequence")
    return views


def measures(row, whole):
    r = row["result"]
    a,b = r["initial"],r["correction"]
    stats = {k:b[k]+(a[k] if whole else 0) for k in (*TIMES,*VOLUME)}
    # The older run is retained on disk even for the clean solve.
    stats["stored_bytes"] = b["stored_bytes"]+(a["stored_bytes"] if row["mode"]=="fresh" else 0)
    stats.update(proposals=r["new"]+20*whole,checks=r["calls"]+20*whole,retests=len(r["rechecked"]))
    return stats


def results(rows, supplement, views):
    out = ["# Simultaneous corrections", "",
           "Three tasks × three rotations. Totals include every completed observation. The interrupted "
           "observation has unknown cost. The last column counts the original run where it survives.",""]
    trials = [r for r in rows if r["kind"]=="trial" and r["ok"]]
    for whole in (False,True):
        out += ["## "+("Initial work and correction" if whole else "Correction only"),"",
                "| Method | Verified | Proposals | Checks | Retests | CPU s | Elapsed s | Commands | Submitted B | Returned B | Kept B |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        data = {mode:{(r["field"],r["repeat"]):measures(r,whole) for r in trials if r["mode"]==mode}
                for mode in MODES}
        per = []
        for mode, group in data.items():
            t = Counter()
            for cell in group.values():
                t.update(cell)
            n = len(group)
            out.append(f"| {mode} | {n}/9 | {t['proposals']} | {t['checks']} | {t['retests']} | "
                       f"{t['cpu_s']:.3f} | {t['wall_s']:.3f} | {t['commands']} | {t['submitted_bytes']} | "
                       f"{t['returned_bytes']} | {t['stored_bytes']} |")
            per.append(f"{mode} {t['cpu_s']/n:.3f} CPU s and {t['checks']/n:.2f} checks")
        out += ["","Recorded cost per verified result was "+", ".join(per)+". "
                "All-eligible costs are lower bounds because one slot was lost.","",
                "For the first method, counts give lower / tied / higher costs on completed pairs. "
                "The final column gives the median paired CPU difference and its range in seconds.","",
                "| Pair | Pairs | Checks | CPU | Elapsed | Submitted | Returned | Kept | CPU difference |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for x,y in combinations(MODES,2):
            a,b = data[x],data[y]
            shared = sorted(a.keys() & b.keys())
            def differences(k):
                return [a[j][k]-b[j][k] for j in shared]

            def counts(k):
                d = differences(k)
                return f"{sum(v<0 for v in d)}/{d.count(0)}/{sum(v>0 for v in d)}"

            d = differences("cpu_s")
            out.append(f"| {x} vs {y} | {len(shared)} | {counts('checks')} | {counts('cpu_s')} | {counts('wall_s')} | "
                       f"{counts('submitted_bytes')} | {counts('returned_bytes')} | {counts('stored_bytes')} | "
                       f"{median(d):+.3f} [{min(d):+.3f}, {max(d):+.3f}] |")
        out.append("")
    direct = [r["result"] for r in rows if r["kind"]=="direct"]
    isolated = supplement["result"]["correction"]
    out += [f"Direct calculation succeeded {len(direct)}/9 times. Both calculators together used "
            f"{sum(r['by_version']['11']['cpu_s'] for r in direct):.3f} CPU s for the changed inputs, "
            f"{sum(r['totals']['cpu_s'] for r in direct):.3f} CPU s for both versions. "
            "These calculations do not maintain a research record.","",
            f"The separate all-eligible mathematics repeat succeeded with {supplement['result']['calls']} checks, "
            f"{isolated['cpu_s']:.3f} CPU s and {isolated['wall_s']:.3f} elapsed s for the correction. "
            "It is excluded from the primary counts.","",
            "## Trace before repair","",
            "| Task | Input changes | Broken links | Full bytes | Compact bytes | Full tokens | Compact tokens |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for label,v in zip(FIELDS,views,strict=True):
        out.append(f"| {label} | {v['direct']} | {v['edges']} | {v['full']['bytes']} | {v['compact']['bytes']} "
                   f"| {v['full']['tokens']} | {v['compact']['tokens']} |")
    out.append("")
    for k in ("bytes","tokens"):
        full,compact = (sum(v[t][k] for v in views) for t in ("full","compact"))
        require(2*compact<=full, "Failed compactness gate")
        out.append(f"Compact output used {compact:,} of {full:,} {k}, down {100*(1-compact/full):.1f}%.")
    out += ["","All 12 edit sequences reached their final independent answer. Both orders and the outage "
            "count as controls. Only the three single-step dual changes enter the size comparison. "
            "Token counts use o200k_base. See the [methods and limitations](README.md).",""]
    return "\n".join(out)


def replay():
    bank,keys,_ = inputs(HERE/"cases",HERE/"replication")
    rows, (supplement,) = records("timing"), records("supplement")
    jobs = list(schedule(FIELDS,MODES))
    for i,(row,order) in enumerate(zip(rows,jobs,strict=True)):
        grade(row,order,keys[order["field"]],failed=i==21)
    grade(supplement,jobs[21],keys["math"])
    return results(rows,supplement,check_controls(bank,keys))


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = HERE/"results.md"
    text = replay()
    if args.write:
        path.write_text(text,encoding="utf-8")
    require(path.read_text(encoding="utf-8")==text, "Stale report")
    print(text,end="")
