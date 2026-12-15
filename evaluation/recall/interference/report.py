"""Recompute the interference comparison, including failure charges and sensitivity."""
from argparse import ArgumentParser
import csv
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as a

NAMES = dict(direct="Direct", frozen="Frozen", automatic="Automatic", browse="Ranked",
             somem="SoMem", only="Ranking only")


def ratio(n, d):
    return f"{n/d:.3f}" if d else "—"


def table(labels, data):
    rows = [labels, ["---"] + ["---:"]*(len(labels)-1), *data]
    return ["| " + " | ".join(map(str, row)) + " |" for row in rows] + [""]


def join(selections):
    return " / ".join(map(str,selections))


def csv_rows(rows):
    out = StringIO()
    writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def report(people, items, counts):
    primary = [r for r in items if r["rule"]=="author"]
    a.check(len(primary)==768 and set(counts)=={p["slot"] for p in people}, "Missing score or prices")
    starts = sorted((p["start"], p["trial"]) for p in people if p["start"] is not None)
    sequence = [i for _,i in starts]
    summary, usage, expense, costs, surfaces = [], [], [], [], []
    for key in a.METHODS:
        panel, trials = a.subset(primary,key), a.subset(people,key)
        a.check(len(panel)==128 and len(trials)==16, "Unmatched arm")
        score = a.totals(panel)
        name = NAMES[key]
        perfect = sum(all(r["correct"] for r in panel if r["trial"]==t["trial"]) for t in trials)
        valid = sum(p["status"]=="received" for p in trials)
        summary.append([name, score["full"],score["supported"],score["absent"],score["available"],
                        score["numbers"],score["refs"],score["unseen"],score["unsupported"],perfect,valid])
        use = []
        for act in ("find","suggest","open","calc"):
            uses = [p["commands"].get(act,0) for p in trials]
            use.append(join((sum(bool(t) for t in uses),sum(uses))))
        usage.append([name,*use,sum(p["failed"] for p in trials),sum(p["unconfirmed"] for p in trials),
                      sum(r["correct"] and r["find_only"] for r in panel),
                      sum(r["correct"] and r["suggest_only"] for r in panel)])
        row=[name]
        for metric in ("tokens","elapsed","cpu"):
            observed = a.cost(trials,metric,False)
            charged = a.cost(trials,metric,True)
            row.extend([round(observed,3),round(charged,3),ratio(charged,score["full"])])
        costs.append(row)
        expense.append([name,sum(p["records"] for p in trials),sum(p["distinct"] for p in trials),
                        sum(sum(p["commands"].values()) for p in trials),round(sum(p["setup"] for p in trials),3),
                        round(sum(p["observer"] for p in trials),3)])
        surfaces.append([name,*[sum(counts[t["slot"]][label] for t in trials) for label in
                            ("opening","requests","replies","calculator","submission")]])
    lines = ["# Matched results", "",
             "## Decision", ""]
    rules = sorted({r["rule"] for r in items})
    decisions = {rule:a.preference(people,[r for r in items if r["rule"]==rule]) for rule in rules}
    passed = decisions["author"] and decisions["second"]
    lines.extend([("The numerical preference criteria passed on both keys." if passed else
                   "The numerical preference criteria did not pass on both keys.")+
                  " The separate disclosure and protocol review is required. [Rule](protocol.md)", "",
                  f"The constant null strategy gets {sum(not r['positive'] for r in primary)//6} of 128 per arm. "
                  "Every session has eight requests. Each condition has 16 sessions in two orders. "
                  "All assigned windows count, including starts without a valid result.", "",
                  "## Answers", "",
                  "Full credit requires the exact value and complete delivered source set, or a correct abstention. "
                  "Available counts positive requests where all required records arrived. Number and source points are "
                  "diagnostics scored separately and include correct abstentions. Unseen counts answers citing at least "
                  "one unreceived record. Unsupported adds attempted answers on absence cases without double counting. "
                  "Perfect and valid count whole sessions.", ""])
    lines += table(["Method","Full","Positive correct","Null correct","Available","Number","Sources",
                    "Unseen","Unsupported","Perfect","Valid"],summary)
    title_only = {"Q08","Q45","Q53","Q54"}
    secondary = []
    for key in a.METHODS:
        group = a.subset(primary,key)
        easy = [r for r in group if r["id"] in title_only]
        a.check(len(easy)==8 and all(not r["positive"] for r in easy),"Different title absences")
        harder = [r for r in group if r["id"] not in title_only]
        secondary.append([NAMES[key],a.totals(easy)["full"],a.totals(harder)["absent"],a.totals(harder)["full"]])
    lines += ["## What the free inventory reveals","",
              "The [pretrial challenge](review/challenge/challenge.md) found four missing profiles "
              "recognizable by title alone. Those are Q08, Q45, Q53 and Q54 in the second reading. "
              "The table separates their eight appearances from the other 120 requests. A null can be "
              "correct without showing why the evidence was inadequate.",""]
    lines += table(["Method","Title nulls / 8","Other nulls / 24","Other full / 120"],secondary)
    lines += ["## Resources", "",
              "For incomplete or invalid windows, charge all allowances. A missing start contributes no measured "
              "usage and full charges. Charged / full includes losses. Evidence tokens price complete delivered "
              "lines, including repeats. Time is summed wall seconds. CPU is child computation in seconds.", ""]
    lines += table(["Method","Observed tokens","Charged","Charged / full","Observed time","Charged","Charged / full",
                    "Observed CPU","Charged","Charged / full"],costs)
    lines += table(["Method","Lines","Distinct within sessions","Commands","Setup seconds","Observer CPU s"],expense)
    lines += ["Counts below use o200k_base on the public instrument. Acknowledged on-time output is counted once. "
              "Request and submission text are counted independently. These are observable strings. Model context, "
              "private reasoning, billing and human labor are unmeasured.", ""]
    lines += table(["Method","Opening","Requests","Replies","Calculator output","Submission"],surfaces)
    lines += ["## Use of the tools", "",
              "Each operation column gives sessions using it / total calls. The last two columns count full answers "
              "for which at least one required source arrived exclusively through that operation. Removing it might "
              "change behavior. Only the assigned comparison tests the option itself.", ""]
    lines += table(["Method","Find","Suggest","Open","Compute","Failed computations","Unconfirmed events",
                    "Find exclusive","Suggestion exclusive"],usage)
    lines += ["## Paired comparisons", "",
              "Each entry gives Ranked wins / ties / losses on the same request and block. For the primary contrast "
              "the rankings are identical. Only access to literal search and its description differ. Repeats of a "
              "question, shared budgets and session order induce dependence.", ""]
    domains = sorted({r["domain"] for r in primary})
    groups = [("All",primary)]+[("Block "+str(i+1),[r for r in primary if r["block"]==i]) for i in (0,1)]
    groups += [(d,[r for r in primary if r["domain"]==d]) for d in domains]
    others = [m for m in a.METHODS if m!=a.LEFT]
    lines += table(["Subset",*[NAMES[k] for k in others]],
                   [[name,*[join(a.paired(group,k)) for k in others]] for name,group in groups])
    lines += ["## Independent and alternative readings","",
              "The first two readings control the decision. Each Q row changes one ambiguous reading. Together "
              "changes all three. Preferences use charged cost, with measured cost shown for sensitivity.", ""]
    rows = []
    for rule in ["author","second",*sorted(k for k in rules if k not in ("author","second"))]:
        group = [r for r in items if r["rule"]==rule]
        rows.append([rule,*[a.totals(a.subset(group,k))["full"] for k in a.METHODS],join(a.paired(group)),
                     decisions[rule],a.preference(people,group,False)])
    lines += table(["Reading",*[NAMES[k] for k in a.METHODS],"W / T / L","Charged","Observed"],rows)
    lines += ["## Sensitivity to the choice of sessions and fields","",
              "Removing a session removes its entire budget and both orders. Removing a field keeps the entire "
              "session cost since a single request can obtain evidence for several questions. Each comparison "
              "reapplies the numerical rule. The table measures sensitivity to omissions.",""]
    lines += table(["Remove","Index or field","Author W / T / L","Second W / T / L","Both pass"],
                   [[kind,label,join(first),join(second),decision]
                    for kind,label,first,second,decision in a.sensitivity(people,items)])
    lines += ["## Restart sensitivity", "",
              "The host lost the observers for trials 16 and 17. The primary comparison retains both as "
              "failures with full charges. Measured times and costs on those two rows are lower bounds. "
              "The following split uses assignment order. Different sessions can have different difficulty. "
              "Elapsed time on either side of the restart is not a randomized comparison.", ""]
    split = []
    for label,lo,hi in (("Before",1,15),("Interrupted",16,17),("After",18,96)):
        for m in a.METHODS:
            trials = [p for p in people if lo<=p["trial"]<=hi and p["method"]==m]
            if not trials:
                continue
            base = [r for r in primary if lo<=r["trial"]<=hi and r["method"]==m]
            split.append([label,NAMES[m],sum(p["status"]=="received" for p in trials),len(trials),
                          a.totals(base)["full"],len(base),a.cost(trials,"tokens",True),
                          round(a.cost(trials,"elapsed",True),2)])
    lines += table(["Period","Method","Valid","Sessions","Correct","Requests","Charged tokens",
                    "Charged seconds"],split)
    lines += ["To retain the same tasks for all six methods, omit each affected session in its block "
              "across every method. The last comparison restricts to complete assignment groups after "
              "the restart. The first and second keys are scored separately.", ""]
    cells = {(p["block"],p["session"]) for p in people}
    pairs = []
    for label,threshold in (("Omit interrupted groups",16),("Post-restart groups",1)):
        remove = {(p["block"],p["session"]) for p in people if threshold<=p["trial"]<=17}
        keep = cells-remove
        sample = [p for p in people if (p["block"],p["session"]) in keep]
        a.check(len(sample)==len(keep)*len(a.METHODS),"Uneven restart subset")
        for key in ("author","second"):
            rows = [r for r in items if r["rule"]==key and (r["block"],r["session"]) in keep]
            pairs.append([label,key,len(keep)*8,*[a.totals(a.subset(rows,m))["full"] for m in a.METHODS],
                          join(a.paired(rows)),a.preference(sample,rows)])
    lines += table(["Subset","Key","Per arm",*[NAMES[m] for m in a.METHODS],"W / T / L","Pass"],pairs)
    lines += ["## Start and closure checks","",
              f"{len(sequence)} of 96 assignments opened. " +
              ("All observed starts followed the registered order." if sequence==sorted(sequence)
               else "The observed start order differed from staging."), "",
              "Observed starts in sequence", "", "`"+", ".join(map(str,sequence))+"`", ""]
    failures = [[t["trial"],NAMES[t["method"]],t["status"],t["tokens"],round(t["elapsed"],2)]
                for t in people if t["status"] != "received"]
    if failures:
        lines += table(["Trial","Method","Terminal state","Tokens","Seconds"],failures)
    return "\n".join(lines),csv_rows(primary)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true",help="Write a first report to an empty target")
    p.add_argument("--tokens",action="store_true",help="Reprice visible text with the local tokenizer")
    opt = p.parse_args()
    encoder = None
    if opt.tokens:
        import tiktoken
        encoder = tiktoken.get_encoding("o200k_base")
    with TemporaryDirectory() as folder:
        people, items, prices = a.evaluate(HERE,Path(folder)/"runtime",encoder)
    visible = HERE/"visible.json"
    if opt.record:
        a.check(bool(prices), "Use --tokens for the first report")
        with visible.open("x") as out:
            out.write(json.dumps(prices,sort_keys=True)+"\n")
    counts = json.loads(visible.read_bytes())
    if encoder:
        a.check(counts==prices, "Repricing disagreement")
    md, rows = report(people,items,counts)
    for name, body in (("results.md",md),("outcomes.csv",rows),
                       ("sessions.json",json.dumps(people,sort_keys=True,indent=2)+"\n")):
        if opt.record:
            with (HERE/name).open("xb") as out:
                out.write(body.encode())
        else:
            a.check((HERE/name).read_bytes()==body.encode(), "Different report "+name)
    print("Reconstructed all matched sessions, evidence charges and responses on both keys.")


if __name__ == "__main__":
    main()
