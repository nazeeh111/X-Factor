"""Draw the paired and interrupted tables from the independently regraded rows."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bench import ARMS, verified


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(out,columns,items):
    out.append("| "+" | ".join(columns)+" |")
    out.append("|"+" --- |"*len(columns))
    for row in items:
        require(len(row)==len(columns),"Column mismatch")
        out.append("| "+" | ".join(map(str,row))+" |")
    out.append("")


def seconds(x):
    return "—" if x is None else f"{x:.1f}"


def rate(x,n):
    return seconds(x/n if n else None)


def outcomes(rows):
    n=len(rows)
    hits=sum(r["transferable"] for r in rows)
    valid=sum(r["verified"] for r in rows)
    replay=sum(r["reproduced"] for r in rows)
    supported=sum(r["assessment"]=="supported" for r in rows)
    both=sum(sum(r["transferable"] for r in rows if r["task"]==case)==2 for case in "ABC")
    return (n,hits,valid,replay,supported,both)


def costs(rows):
    occupied=sum(r["duration_s"] for r in rows)
    n,hits,valid,*_=outcomes(rows)
    return (seconds(occupied),n*900,rate(occupied,hits),rate(n*900,hits),
            rate(occupied,valid),rate(n*900,valid))


def endpoints(r):
    return [r["early"],r["base"],r["rerun"]["base"],r["rerun"]["correction"],r["rerun"]["stress"]]


def points(rows):
    totals=[sum(t["points"] for t in block) for block in zip(*map(endpoints,rows),strict=True)]
    rates=[f"{s*36/(len(rows)*seconds):.2f}" for s,seconds in zip(totals,(300,900,900,900,900),strict=True)]
    return (*totals," / ".join(rates))


def component_counts(records):
    for case in "ABC":
        scores=[endpoints(r) for r in records if r["task"]==case]
        require(scores,"Missing subject")
        fields=sorted(scores[0][0]["checks"])
        require(all(sorted(t["checks"])==fields for row in scores for t in row),"Different components")
        for name in fields:
            yield (case,name,len(scores),*(sum(x[i]["checks"][name] for x in scores) for i in range(5)))


def procedure(group):
    for name in ARMS:
        assigned=[r for r in group if r["method"]==name]
        if not assigned:
            continue
        ledger=[r["ledger"] for r in assigned]
        logged=sum(v["attempts"] is not None for v in ledger)
        actions=sum(v["events"]["commands"].count("research") for v in assigned)
        commits=[r["commits"] for r in assigned if r["commits"] is not None]
        yield (name,len(assigned),logged,actions,
               sum(bool(v.get("matched")) for v in ledger),
               sum(bool(v["recorded"]) for v in ledger),
               sum(commits) if commits else "—")


def resources(rows):
    events=[r["events"] for r in rows]
    artifacts=("final.json","evidence/solve.py","report.md")
    checks=[v for r in rows for v in r["checks"].values()]
    def total(field):
        values=[r[field] for r in rows if r[field] is not None]
        shown=seconds(sum(values) if values else None)
        return shown if len(values)==len(rows) else f"{shown} ({len(values)}/{len(rows)})"
    return (total("setup_s"),total("wait_s"),total("controller_close_s"),
            sum(e["tool_invocations"] for e in events),sum(e["failed_calls"] for e in events),
            sum(e["unmatched_starts"] for e in events),f'{sum(e["tool_cpu_s"] or 0 for e in events):.3f}',
            sum(sum(r["bytes"].get(file,0) for file in artifacts) for r in rows),len(checks),
            sum(c["exit"]!=0 for c in checks),
            f'{sum(c["cpu_s"] for c in checks):.3f}',seconds(sum(c["wall_s"] for c in checks)))


def details(r):
    label=r["method"]
    name=f"{r['task']}/{r['reader']}"
    return (label,r["task"],r["repeat"],name,seconds(r["first_s"]),seconds(r["duration_s"]),
            r["stopped"],r["changes"],r["submitted"],r["distinct"]," / ".join(str(t["points"]) for t in endpoints(r)),
            r["assessment"],int(r["reproduced"]),int(r["verified"]),int(r["transferable"]))


def keyed(rows):
    pairs={(r["task"],r["repeat"]):r for r in rows}
    require(len(pairs)==len(rows),"Duplicate case")
    return pairs


def paired(arms):
    for left,right in (("current","native"),("current","frozen"),("record","current"),
                       ("current","auto"),("current","loop")):
        a,b=keyed(arms[left]),keyed(arms[right])
        require(set(a)==set(b) and len(a)==6,"Broken pairing")
        for field in ("transferable","verified","early","base","correction","stress","duration_s"):
            def number(r):
                if field in ("early","base"):
                    return r[field]["points"]
                if field in ("correction","stress"):
                    return r["rerun"][field]["points"]
                return r[field]
            sign=-1 if field=="duration_s" else 1
            difference={i:sign*(number(a[i])-number(b[i])) for i in a}
            diffs=list(difference.values())
            def value(n):
                return f"{n:+.1f}" if field=="duration_s" else f"{n:+d}"
            yield (left,right,"seconds saved" if sign<0 else field,value(sum(diffs)),
                   sum(x>0 for x in diffs),diffs.count(0),sum(x<0 for x in diffs),
                   *(value(sum(x for i,x in difference.items() if i[0]!=omit)) for omit in "ABC"))


def audit(rows):
    plan=verified()["schedule"]
    both=[("prior",p) for p in plan[:8]]+[("resumed",p) for p in plan]
    for r,(group,p) in zip(rows,both,strict=True):
        require((r["cohort"],r["method"],r["task"],r["repeat"],r["uid"])==
                (group,p["arm"],p["task"],p["repeat"],group+"-"+p["id"]),"Schedule mismatch")
        require(p["seconds"]==900 and 0<=r["duration_s"]<=900,"Time mismatch")
        require(all(type(r[k]) is int and r[k]>=0 for k in
                    ("submitted","changes","deletions","empty","distinct")) and
                r["changes"]>=r["submitted"]+r["deletions"]+r["empty"] and
                r["distinct"]<=r["submitted"] and bool(r["distinct"])==bool(r["submitted"]) and
                (0<=r["first_s"]<=r["duration_s"]+1e-6 if r["submitted"] else r["first_s"] is None),
                "Observation summary")
        valid=(r["eligible"] and r["safe"] and r["reproduced"] and r["assessment"]=="supported"
               and r["base"]["points"]==100 and r["rerun"]["base"]["points"]==100)
        complete=valid and all(r["rerun"][k]["points"]==100 for k in ("correction","stress"))
        require(r["verified"] is valid and r["transferable"] is complete,"Unsupported scientific endpoint")
        require(all(type(t["points"]) is int and 0<=t["points"]<=100 for t in endpoints(r)),"Score")


def render(rows):
    audit(rows)
    out=["# Blind transfer results by assigned workflow","",
         "All measurements include failures. The resumed cohort is the matched comparison. "
         "The first eight observations on the earlier host form a separate interrupted series. "
         "The remaining 28 slots on that host never opened and have no observed outcomes. "
         "[Protocol](protocol.md) · [Continuation](continuation.md) · [Review decisions](decisions.json)",""]
    for cohort,title in (("resumed","Resumed comparison"),("prior","Earlier host")):
        group=[r for r in rows if r["cohort"]==cohort]
        arms={name:[r for r in group if r["method"]==name] for name in ARMS}
        if cohort=="prior":
            arms={"pooled":group}
        out.extend(["## "+title,"",
                    "Transfer requires a verified base result plus full correction and stress scores. "
                    "Replay counts an exact typed JSON match on the base input. Support is the blind scientific judgement. "
                    "Repeated successes require both trials in one case to transfer.",""])
        def compare(fn):
            for name,records in arms.items():
                yield (name,*fn(records))
        if cohort=="resumed":
            table(out,["Assignment","Trials","Transfer","Base verified","Replay","Supported","Repeated cases"],
                  compare(outcomes))
        else:
            n,h,v,r,m,_=outcomes(group)
            out.extend([f"Of {n} observations, {h} transferred and {v} verified on the base input. "
                        f"{r} reproduced their own answers and {m} had supported methods. "
                        "The pooled row describes costs. Do not use it to rank workflows.",""])
        out.extend(["### Cost per verified result","",
            "Opened seconds run from receipt of instructions to closure, capped at 900 per assignment. "
            "Budgeted seconds count the full allowance even for early stops. Ratios use totals, including failed efforts. "
            "A dash denotes an undefined ratio or unavailable measurement. Parallel times add.",""])
        table(out,["Assignment","Opened s","Budget s","Opened / transfer","Budget / transfer",
                   "Opened / base","Budget / base"],compare(costs))
        out.extend(["### Scientific partial progress","",
            "Each score is the total of the 0–100 point rubric over the assigned trials. "
            "Read each group of five as answer at 300 seconds, submitted answer at close, "
            "base replay, corrected input and stress input. "
            "The last column divides each total by 100 and the corresponding allocated hours "
            "(300 seconds per early observation and 900 per final observation). "
            "These rates count fractions of numerical credit. They do not imply a supported method.",""])
        table(out,["Assignment","Early","Final","Base replay","Correction","Stress","Fractions per hour"],compare(points))
        out.extend(["### Passed numerical checks","",
                    "Counts pool the trials within a case. Each row is one rubric component. "
                    "Missing answers and failed checks earn no pass. Numerical credit is separate from report review.",""])
        table(out,["Case","Component","Trials","Early","Final","Base replay","Correction","Stress"],
              component_counts(group))
        out.extend(["### Recorded workflow use","",
                    "A matched ledger has the closing answer as its last certificate. Research calls count "
                    "successful metered launches. Commits are supplemental counts of local AutoResearch commits "
                    "after setup. The original receipts cover neither those counts nor the Git histories. "
                    "These signals cannot establish which instructions an investigator read.",""])
        table(out,["Assignment","Trials","Ledgers","Research calls","Matched","One-step records","Commits"],
              procedure(group))
        if cohort=="resumed":
            out.extend(["### Matched differences","",
                        "Each row pairs the same case and repeat. A positive difference favours the left assignment. "
                        "Differences sum counts, points or seconds saved. The last three columns remove each case in turn. "
                        "There are three case clusters with two observations per arm per case.",""])
            table(out,["Left","Right","Metric","Difference","Wins","Ties","Losses","Omit A","Omit B","Omit C"],paired(arms))
        out.extend(["### Metered costs","",
                    "Setup, recorded controller wait and close times are separate from the participant clock. "
                    "For the one desk staged before recovery the wait covers only the resumed controller. "
                    "A subtotal with incomplete coverage shows the observed count in parentheses. "
                    "Tool counts include failed and unpaired launches where logged. Tool CPU covers recorded exits only. "
                    "Bytes count final answer, program and report. Reproduction runs use approved submissions only. "
                    "These totals omit model inference, unmetered shell work, authoring and technical review.",""])
        table(out,["Assignment","Setup s","Logged wait s","Close s","Launches","Errors","No exit","Tool CPU s",
                   "Bytes","Reruns","Nonzero","Rerun CPU s","Rerun wall s"],compare(resources))
        out.extend(["### Every observation","",
                    "First is the first observed nonempty JSON object accepted by the strict reader. "
                    "Changes include empty files, malformed writes and deletions. The Objects column counts valid writes "
                    "even when repeated. Distinct counts different valid byte strings within a trial. "
                    "Read the scores in the order above. The review ID points to the anonymous method decision.",""])
        first=[r["first_s"] for r in group if r["first_s"] is not None]
        if first:
            out.extend([f"The mean first answer time was {sum(first)/len(first):.2f} s "
                        f"({len(first)}/{len(group)} trials). Of {sum(r['changes'] for r in group)} changes "
                        f"{sum(r['empty'] for r in group)} were empty files and "
                        f"{sum(r['deletions'] for r in group)} were deletions.",""])
        table(out,["Assignment","Case","Repeat","Review","First s","Open s","Closure","Changes","Objects","Distinct","Scores",
                   "Review status","Replay","Verified","Transfer"],map(details,group))
    return "\n".join(out)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("rows",type=Path)
    cli.add_argument("--check",type=Path)
    cli.add_argument("--save",type=Path)
    args=cli.parse_args()
    text=render(json.loads(args.rows.read_bytes()))
    if args.check:
        require(args.check.read_text()==text,"Reported tables have changed")
        print("Tables agree.")
    elif args.save:
        with args.save.open("x") as dest:
            dest.write(text)
    else:
        print(text,end="")
