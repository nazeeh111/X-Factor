"""Summarize all scheduled observations, including failures, in matching order."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import median


def fmt(value):
    return "—" if value is None else f"{value:.2f}"


def table(header, rows):
    lines = ["| " + " | ".join(str(x) for x in row) + " |"
             for row in (header, ["---"]+["---:"]*(len(header)-1), *rows)]
    return "\n".join(lines)


def report(rows, target):
    groups = defaultdict(list)
    paired = defaultdict(dict)
    for row in rows:
        groups[(row["cohort"],row["arm"])].append(row)
        if row["cohort"]=="primary":
            key=(row["task"],row["repeat"],row.get("stage",1))
            if key in paired[row["arm"]]:
                raise ValueError("Duplicate observation")
            paired[row["arm"]][key]=int(row["verified"])
    if target not in paired:
        raise ValueError("No such primary arm")
    outcomes, timing, operations = [], [], []
    for (cohort, arm), samples in sorted(groups.items()):
        name = arm if cohort=="primary" else arm+" ("+cohort+")"
        count = len(samples)
        yes = lambda key: sum(bool(r.get(key)) for r in samples)
        verified = yes("verified")
        observed = [r["endpoint_s"] for r in samples if r["endpoint_s"] is not None]
        allowed = sum(r["seconds"] for r in samples)
        actual = sum(r["duration_s"] for r in samples)
        outcomes.append([name,count,yes("submitted"),fmt(sum(r["score"] for r in samples)/count),
                         yes("complete"),yes("reproduced"),verified,
                         sum(r["verified"] and r["report"] for r in samples),
                         yes("recorded") if arm in {"frozen","candidate","record","packet","fresh"} else "—"])
        timing.append([name,allowed,fmt(actual),fmt(median(observed) if observed else None),
                       fmt(3600*verified/allowed),fmt(allowed/verified if verified else None),
                       fmt(actual/verified if verified else None)])
        def total(k):
            return sum(r.get(k) or 0 for r in samples)
        def replay(k):
            return sum((r.get("reproduction") or {}).get(k,0) for r in samples)
        operations.append([name,fmt(total("setup_s")),fmt(total("wait_s")),fmt(total("close_s")),
                           total("tool_invocations"),total("failed_calls"),total("unmatched_starts"),
                           sum(r["tool_cpu_s"] is None for r in samples),fmt(total("tool_cpu_s")),
                           fmt(replay("cpu_s")),fmt(replay("wall_s"))])
    differences = []
    for name, records in sorted(paired.items()):
        if name==target:
            continue
        common = sorted(records.keys() & paired[target].keys())
        if not common:
            raise ValueError("Unmatched comparison")
        delta = {k:paired[target][k]-records[k] for k in common}
        pos = sum(d>0 for d in delta.values())
        neg = sum(d<0 for d in delta.values())
        limits = [sum(v for k,v in delta.items() if k[0]!=task)/sum(k[0]!=task for k in common)
                  for task in sorted({k[0] for k in common})]
        hours=sum(r["seconds"] for r in groups[("primary",target)]
                  if (r["task"],r["repeat"],r.get("stage",1)) in delta)/3600
        differences.append([name,len(common),pos,len(common)-pos-neg,neg,fmt((pos-neg)/hours),
                            f"{100*min(limits):+.1f} to {100*max(limits):+.1f}"])
    arms = sorted(paired)
    by_case = [[f"{k[0]} · {k[1]} · {k[2]}"] + [paired[n].get(k,"—") for n in arms]
               for k in sorted(set.union(*(set(v) for v in paired.values())))]
    detail = []
    for r in rows:
        key = r["arm"] if r["cohort"]=="primary" else r["arm"]+" ("+r["cohort"]+")"
        detail.append([r["id"],key,r["task"],r["repeat"],r.get("stage",1),
                       r["stop"],fmt(r["score"]),r["method"],int(r["reproduced"]),int(r["verified"]),
                       fmt(r["endpoint_s"]),fmt(r["duration_s"]),fmt(r["tool_cpu_s"])])
    return "\n\n".join([
        "# Scheduled outcomes",
        "## Evidence",
        "Mean score is numerical partial credit on a 0–1 scale. Full means every scientific check passed. "
        "Replay means the clean solver output matched the submitted answer, even when wrong. "
        "Verified also requires a supported method and intact trial. The report column counts verified results with a report. "
        "Ledger counts observed procedure completion, independent of correctness.",
        table(["Assignment","N","Submitted","Mean","Full","Replay","Verified","With report","Ledger"],outcomes),
        "## Time and yield",
        "All times are in seconds. Endpoint is the median observation time of the selected answer among nonempty submissions. "
        "Elapsed includes failed windows, measured from opening through closure. A missed start retains its full allowance "
        "and has zero opened seconds. Use allowance to compare at a fixed cost.",
        table(["Assignment","Allowed","Elapsed","Endpoint","Verified per allowed hour","Allowed per verified","Elapsed per verified"],timing),
        "## Additional costs",
        "Setup and wait precede opening. Close covers observed controller work after closure. Sums use available measurements. "
        "Launches and errors are foreground scientific commands. Open counts launches missing exits. No CPU counts windows "
        "with no completed measurement. CPU totals are lower bounds on local work. Replay uses a fresh process per solver.",
        table(["Assignment","Setup","Wait","Close","Launches","Errors","Open","No CPU","Tool CPU","Replay CPU","Replay elapsed"],operations),
        "## Paired verified outcomes",
        f"Each comparison is from the perspective of **{target}**. Pair on task, repeat and stage. "
        "The final column is the range of differences in percentage points when leaving out one task at a time. "
        "It is a sensitivity check across three tasks. No population confidence interval follows.",
        table(["Other assignment","Pairs","Wins","Ties","Losses","Difference per allowed hour","Omit one task"],differences),
        table(["Task · repeat · stage", *arms],by_case),
        "## All windows",
        "Rows follow registration order. A dash indicates no observation or an inapplicable field.",
        table(["ID","Assignment","Task","Block","Stage","Stop","Score","Method","Replay","Verified","Endpoint","Elapsed","CPU"],detail)
    ])+"\n"


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows",type=Path)
    parser.add_argument("--target",default="candidate")
    parser.add_argument("--check",type=Path)
    args = parser.parse_args()
    rendered = report(json.loads(args.rows.read_bytes()),args.target)
    if args.check:
        if args.check.read_text()!=rendered:
            raise ValueError("Tables changed")
    else:
        print(rendered,end="")
