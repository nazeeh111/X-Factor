"""Reconstruct both stages from the sealed truth tables, without calling the solver."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
BANK = HERE.parent/"repair"
ROOT = HERE.parents[1]
ARMS = ("whole", "target", "fresh")
FIELDS = ("math", "science", "engineering")


def need(test, detail):
    if not test:
        raise ValueError(detail)


def inputs():
    pins = {path:sha for sha,path in (s.split("  ") for s in (HERE/"runtime.sha256").read_text().splitlines())}

    def read(path):
        raw = path.read_bytes()
        need(sha256(raw).hexdigest()==pins[str(path.relative_to(ROOT))], "Changed assignment or data")
        return json.loads(raw)

    data = read(BANK/"cases/inputs.json")
    keys = read(BANK/"cases/answers.json")
    need(keys==read(BANK/"replication/results.json"),"Independent values differ")
    return data,keys,read(HERE/"order.json")


def digest(key):
    raw = (json.dumps(key, sort_keys=True, ensure_ascii=False)+"\n").encode()
    return sha256(raw).hexdigest()


def expected(plan,case,keys):
    rows = case["nodes"]
    # Compute every ancestry and every transitive input set in forward order.
    support, proof, old_valid = {}, {}, set()
    corrected = keys["00" if plan["edit"]=="format" else "11"]
    drift = set(case["original"]) if plan["edit"]=="format" else {r["group"] for r in case["revisions"]}
    retested = []
    for i,node in enumerate(rows,1):
        n = node["id"]
        dependencies = node["parents"]
        proof[n] = {n}.union(*(proof[p] for p in dependencies))
        support[n] = {node["group"]}.union(*(support[p] for p in dependencies))
        if all(p in old_valid for p in dependencies):
            if support[n] & drift:
                retested.append(i)
            if keys["00"][n]==corrected[n]:
                old_valid.add(n)
    goal = next(n for n in rows if n["parents"]) if plan["position"]=="first" else rows[-1]
    name = goal["id"]
    required = proof[name]
    if plan["arm"]=="fresh":
        retested = []
        old_valid = set()
    here = [n for n in retested if plan["arm"]=="whole" or rows[n-1]["id"] in required]
    added = required-old_valid
    later = set(proof)-required-old_valid
    return dict(target=name,original_attempt=rows.index(goal)+1,required=len(required),
        requested=dict(rechecked=here,added=len(added),checks=len(here)+len(added),
                       digest=digest({k:corrected[k] for k in required}),commands=2+len(added)+bool(added)),
        deferred=dict(rechecked=[n for n in retested if n not in here],added=len(later),
                      checks=len(retested)-len(here)+len(later),digest=digest(corrected),commands=3+len(later)+bool(later)))


def timing(x):
    need(all(type(x[key]) in (int,float) and isfinite(x[key]) and x[key]>0
             for key in ("cpu_s","wall_s")), "Uncharged job")


def agrees(row, fields):
    # Record IDs, booleans and integers must never compare as interchangeable.
    return all(k in row and json.dumps(row[k],allow_nan=False)==json.dumps(v,allow_nan=False)
               for k,v in fields.items())


def stage(row, expect):
    need(agrees(row, expect),"Wrong scheduled work or result")
    timing(row)
    for key in ("commands","returned_bytes","submitted_bytes","stored_bytes"):
        need(type(row[key]) is int and row[key]>=0, "Invalid count")
    need(row["stored_bytes"]>0 and row["returned_bytes"]>0 and
         bool(row["submitted_bytes"])==bool(row.get("added",1)), "Missing evidence")


def verify(records, *, preview=False):
    bank,keys,order = inputs()
    need(len(order)==72 and len(records)>=3 and
         (len(records)<=147 if preview else len(records)==147), "Incomplete or unexpected assignments")
    for row,field in zip(records[:3],FIELDS,strict=True):
        need(row["event"]=="setup" and row["field"]==field,"Changed setup")
        stage(row["result"],dict(checks=20,commands=24,digest=digest(keys[field]["00"])))
    results = {}
    for i,p in enumerate(order,1):
        if preview and len(records)<2*i+3:
            break
        start,end = records[2*i+1:2*i+3]
        fields = dict(slot=i,**p)
        need(len(start)==len(fields)+1 and agrees(start,dict(fields,event="start")) and
             agrees(end,dict(fields,event="end")), "Different plan")
        timing(end["cost"])
        idx = p["field"],p["block"],p["edit"],p["position"],p["arm"]
        need(idx not in results,"Duplicate")
        results[idx] = end
        if "error" in end:
            need("result" not in end and end["error"], "Failure counted as a result")
            continue
        ans = expected(p,bank[p["field"]],keys[p["field"]])
        result=end["result"]
        need(agrees(result,{k:ans[k] for k in ("target","required","original_attempt")}),"Changed objective")
        for name in ("requested","deferred"):
            stage(result[name],ans[name])
        for name in ("wall_s","cpu_s"):
            need(result["requested"][name]+result["deferred"][name]<=end["cost"][name]+.000002,
                 "Undercharged process")
    return results


def totals(rows):
    early, late = Counter(),Counter()
    for row in rows:
        if "result" not in row:
            early.update(row["cost"])
            continue
        for tag, counts in (("requested",early),("deferred",late)):
            for k,x in row["result"][tag].items():
                if type(x) in (int,float):
                    counts[k]+=x
    return early,late


def report(rows):
    def fmt(v):
        return str(round(v,4)) if isinstance(v,float) else str(v)
    print("Sample arm successes checks CPU wall commands returned_B proposed_B persistent_B "
          "later_checks later_CPU later_wall later_returned_B CPU_per_answer both_CPU")
    for label in ("all", *FIELDS, "format", "values", "first", "last"):
        for arm in ARMS:
            cases=[r for i,r in rows.items() if i[-1]==arm and (label=="all" or label in i)]
            n=sum("result" in r for r in cases)
            a,b=totals(cases)
            print(label,arm,f"{n}/{len(cases)}",*(fmt(a[k]) for k in
                ("checks","cpu_s","wall_s","commands","returned_bytes","submitted_bytes","stored_bytes")),
                b["checks"],fmt(b["cpu_s"]),fmt(b["wall_s"]),b["returned_bytes"],
                fmt(a["cpu_s"]/n) if n else "-",fmt(a["cpu_s"]+b["cpu_s"]))
    if any("error" in r for r in rows.values()):
        print("Failures charged at their full observed cost. No retention decision.")
        return
    # A focused retest changes only the order of checks on these ledgers.
    for i,row in rows.items():
        if i[-1]!="target":
            continue
        full = rows[(*i[:-1],"whole")]["result"]
        need(sum(row["result"][tag]["checks"] for tag in ("requested","deferred")) ==
             sum(full[tag]["checks"] for tag in ("requested","deferred")), "Incomplete reconciliation")
    for other in ("whole","fresh"):
        for field in ("checks","cpu_s","wall_s","returned_bytes","stored_bytes"):
            diff=[]
            for i,r in rows.items():
                if i[-1]=="target":
                    a,b=r["result"],rows[(*i[:-1],other)]["result"]
                    diff.append(a["requested"][field]-b["requested"][field])
            print("target minus",other,field,"lower/tied/higher",
                  *(sum(test(x) for x in diff) for test in (lambda x:x<0,lambda x:x==0,lambda x:x>0)),
                  "min/median/max",fmt(min(diff)),fmt(median(diff)),fmt(max(diff)))
    base,subject=(totals(r for i,r in rows.items() if i[-1]==arm)[0] for arm in ("whole","target"))
    print("Retention check",all(4*subject[k]<=3*base[k] for k in ("checks","returned_bytes")))


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("file",type=Path,nargs="?",default=HERE/"trials.jsonl")
    opts=cli.parse_args()
    report(verify([json.loads(raw) for raw in opts.file.read_bytes().splitlines()]))
