"""Reconcile the measurements with the dependency graphs. Never run a proposed checker."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
BANK = HERE.parent / "repair"
METHODS = ("each", "inputs", "one")
ROUTES = ("reuse", "fresh")
FIELDS = ("math", "science", "engineering")


def require(test, label):
    if not test:
        raise ValueError(label)


def agrees(row, expected):
    return all(k in row and type(row[k]) is type(v) and row[k]==v for k,v in expected.items())


def read(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def cases():
    # The reported correction is the simultaneous edit, version 11.
    pins = {name:key for line in (HERE/"runtime.sha256").read_text().splitlines()
            for key,name in [line.split("  ")]}
    def source(path):
        data = path.read_bytes()
        require(sha256(data).hexdigest() == pins[str(path.relative_to(HERE.parents[1]))],
                "Changed input " + path.name)
        return json.loads(data)

    tasks = source(BANK/"cases/inputs.json")
    key = source(BANK/"replication/results.json")
    require(key == source(BANK/"cases/answers.json"), "Readers disagree")
    return tasks, key, source(HERE/"order.json")


def effects(case):
    """Trace each individual input forwards, independent of the grouping code."""
    nodes = case["nodes"]
    support = {n["id"]:set() for n in nodes}
    for source in case["original"]:
        affected = set()
        for n in nodes:
            if n["group"] == source or affected.intersection(n["parents"]):
                support[n["id"]].add(source)
                affected.add(n["id"])
    return support


def expected(case, key, method, route):
    groups = defaultdict(list)
    owner = {}
    support = effects(case)
    for item in case["nodes"]:
        n = item["id"]
        label = {"each":n, "one":None, "inputs":tuple(sorted(support[n]))}[method]
        groups[label].append(n)
        owner[n] = label
    old, now = key["00"], key["11"]
    changed = {item["group"] for item in case["revisions"]}
    edges = {n["id"]:n["parents"] for n in case["nodes"]}
    checked = {}
    attempted = set()
    unaffected = set()

    def keep(k):
        if k in checked:
            return checked[k]
        if not any(support[n].intersection(changed) for n in groups[k]):
            unaffected.update(groups[k])
            checked[k] = True
        else:
            parents = {owner[p] for n in groups[k] for p in edges[n]} - {k}
            runnable = all(keep(p) for p in parents)
            if runnable:
                attempted.add(k)
            checked[k] = runnable and all(old[n] == now[n] for n in groups[k])
        return checked[k]

    warm = route == "reuse"
    new = [k for k in groups if not warm or not keep(k)]
    count = len(new)
    return len(groups), dict(before=len(unaffected) if warm else None, retests=len(attempted), proposals=count,
          proposed_values=sum(len(groups[k]) for k in new), checks=len(attempted)+count,
          commands=(4+count+int(bool(count))) if warm else count+4)


def clock(record):
    require(all(type(record[k]) in (int,float) and math.isfinite(record[k]) and record[k]>0
                for k in ("wall_s", "cpu_s")), "Unmeasured job")


def verify(trials, order, bank, keys):
    require(len(order)==54 and len(trials)==2*len(order), "Incomplete trial log")
    result = {}
    for i, row in enumerate(order):
        a,b = trials[2*i:2*i+2]
        require(agrees(a,dict(row,slot=i+1,event="start")) and len(a)==len(row)+2 and
                agrees(b,dict(row,slot=i+1,event="end")), "Assignment order")
        clock(b["total"])
        field = row["field"]
        label = field,row["block"],row["method"],row["route"]
        require(label not in result, "Duplicate assignment")
        if "error" in b:
            require("result" not in b and b["error"], "Impossible result")
            result[label] = dict(failure=b["error"], total=b["total"])
            continue
        r = b["result"]
        reference = (json.dumps(keys[field]["11"], sort_keys=True, ensure_ascii=False) + "\n").encode()
        require(r["digest"] == sha256(reference).hexdigest(), "Incorrect correction")
        initial, wanted = expected(bank[field],keys[field],row["method"],row["route"])
        require(agrees(r["start"],dict(checks=initial, commands=initial+4)), "Wrong initial calls")
        require(agrees(r["edit"], wanted), "Incorrect repair cost at "+str(i+1))
        for stage in ("start","edit"):
            m = r[stage]
            clock(m)
            require(all(type(m[k]) is int and m[k]>0 for k in ("stored_bytes","returned_bytes","submitted_bytes")),
                    "Missing byte counts")
            if "tokens" in m:
                require(type(m["tokens"]) is int and m["tokens"]>0, "Missing tokens")
        for k in ("wall_s","cpu_s"):
            require(r["start"][k]+r["edit"][k] <= b["total"][k]+.000002, "Undercharged")
        result[label] = r
    return result


def checks(bank, outages, tests):
    direct = [r for r in tests if r["method"]=="direct"]
    require([(r["field"],r["block"]) for r in direct]==[(f,i) for f in FIELDS for i in (1,2,3)],
            "Direct references")
    require(len(outages)==9 and len(tests)==18, "Missing tests")
    for row in outages+tests:
        clock(row["cost"])
    print("Two direct calculations combined, CPU", round(sum(r["cost"]["cpu_s"] for r in direct),6))
    for name in METHODS:
        rows = [r for r in outages if r["method"]==name]
        coverage = [r for r in tests if r["method"]==name]
        require([r["field"] for r in rows]==[r["field"] for r in coverage]==list(FIELDS), "Control order")
        for r,check in zip(rows,coverage,strict=True):
            case = bank[r["field"]]
            support = effects(case)
            counts = defaultdict(int)
            owner = {n:{"each":n, "inputs":tuple(sorted(s)), "one":None}[name] for n,s in support.items()}
            for k in owner.values():
                counts[k]+=1
            needs_prior = {owner[n["id"]] for n in case["nodes"] for p in n["parents"]
                           if owner[p]!=owner[n["id"]]}
            # Three global corruptions per block, three per dependent block,
            # five per quantity. Repeat with each of the four observation sets.
            corruptions = 3*len(counts)+3*len(needs_prior)+5*len(support)
            intended = []
            for source in case["original"]:
                count = sum(source not in s for s in support.values())
                intended.append([source,count if name!="one" else 0,count])
            require(r["missing"]==intended, "Wrong outage")
            require(check["records"]==4*len(counts) and check["quantities"]==4*len(support)
                    and check["rejected"]==4*corruptions
                    and check["correct_siblings_held"]==4*sum(v*(v-1) for v in counts.values()),
                    "Incorrect rejection counts")
        print(name,"held",sum(r["correct_siblings_held"] for r in coverage),
              "rejected",sum(r["rejected"] for r in coverage),
              "visible",sum(n for r in rows for _,n,_ in r["missing"]))


def report(rows):
    def display(r):
        return " | ".join(str(round(v,4)) if isinstance(v,float) else str(v) for v in r)
    print("sample | method | route | complete | checks | retests | quantities proposed | CPU | wall | "
          "calls | proposed B | returned B | persistent B | tokens | CPU per result | failed CPU")
    for field in (*FIELDS, None):
        for name in METHODS:
            for route in ROUTES:
                sample = [r for (f,i,m,a),r in rows.items() if (not field or field==f) and (m,a)==(name,route)]
                failures = [r for r in sample if "failure" in r]
                good = [r["edit"] for r in sample if "edit" in r]
                keys = ("checks","retests","proposed_values","cpu_s","wall_s","commands",
                        "submitted_bytes","returned_bytes","stored_bytes","tokens")
                stats = [sum(v[k] for v in good) if all(k in v for v in good) else "-" for k in keys]
                failed_cpu = sum(v["total"]["cpu_s"] for v in failures)
                print(display([field or "all",name,route,str(len(good))+"/"+str(len(sample)),*stats,
                               (stats[3]+failed_cpu)/len(good) if good else "-",failed_cpu]))
    if any("failure" in r for r in rows.values()):
        print("Incomplete assignments included. No replacement decision.")
        return
    print("method | comparator | quantity | lower | equal | higher | min | median | max | ratio of sums")
    def contrast(a,b):
        for k in ("checks","cpu_s","wall_s","returned_bytes","stored_bytes","tokens","proposed_values"):
            lhs,rhs = [],[]
            for f in FIELDS:
                for i in (1,2,3):
                    x,y = (rows[(f,i,*arm)]["edit"] for arm in (a,b))
                    if k in x and k in y:
                        lhs.append(x[k])
                        rhs.append(y[k])
            if not lhs:
                continue
            delta = [x-y for x,y in zip(lhs,rhs,strict=True)]
            print(display(["-".join(a),"-".join(b),k,sum(v<0 for v in delta),sum(v==0 for v in delta),
                           sum(v>0 for v in delta),min(delta),median(delta),max(delta),sum(lhs)/sum(rhs)]))
    for name in METHODS:
        contrast((name,"reuse"),(name,"fresh"))
    contrast(("inputs","reuse"),("each","reuse"))
    def total(arm, k):
        return sum(v["edit"][k] for (f,i,m,a),v in rows.items() if (m,a)==(arm,"reuse"))
    print("Keep the input grouping example",
          4*total("inputs","checks") <= 3*total("each","checks")
          and all(total("inputs",k)<total("each",k) for k in ("cpu_s","returned_bytes")))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("measurements",type=Path,nargs="?",default=HERE/"trials.jsonl")
    parser.add_argument("--controls",action="store_true")
    args = parser.parse_args()
    data, reference, plan = cases()
    checks(data, read(HERE/"outages.jsonl"), read(HERE/"controls.jsonl"))
    if not args.controls:
        report(verify(read(args.measurements),plan,data,reference))
