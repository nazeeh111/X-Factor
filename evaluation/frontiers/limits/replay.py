"""Recompute the registered contrasts. The two cutoffs in one investigation are paired."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from evidence import windows, require, restore, pinned

ARMS=dict(current="Current",native="Native",frozen="Frozen",short="Short",auto="AutoResearch",mathrsi="MathRSI")
FIELDS=("math","physics","engineering")


def grade_text(r):
    if not r["report"]:
        return "—"
    def mark(g):
        return str(g["level"])+("!" if g["central_error"] else "")+("?" if g["level"] and not g["verified"] else "")
    label = r["label"]
    src = f'results/{r["task"]}/{label}/report.md'
    return f'[{label[-2:]}]({src}) '+"/".join(mark(g) for g in r["readings"])


def ratio(a,b):
    return f"{a/b:.2f}" if b else "—"


def tally(rows,key):
    return sum(r[key] for r in rows)


def pairs(rows,a,b,score="joint",omit=None,block=None):
    def group(arm):
        return {(r["task"],r["repeat"]):r[score] for r in rows if r["arm"]==arm and r["task"]!=omit
                and (block is None or r["repeat"]==block)}
    x,y=group(a),group(b)
    keys=x.keys()&y.keys()
    require(len(keys)==(1 if block else 2)*(1 if "mathrsi" in (a,b) else (3-int(bool(omit)))),"Lost matched case")
    delta=[x[k]-y[k] for k in keys]
    return "/".join(map(str,(sum(v>0 for v in delta),delta.count(0),sum(v<0 for v in delta))))


def tables(data):
    lines=[]
    def section(title,caption,head):
        lines.extend((f"## {title}","",caption,"","| "+head+" |","|"+"---|"*(head.count("|")+1)))
    def emit(*cells):
        lines.append("| "+" | ".join(str(x) for x in cells)+" |")
    early,final=data[::2],data[1::2]
    require(len(final)==len(early)==32 and all(x["id"]==y["id"] for x,y in zip(early,final)),"Cutoff pairing")
    lines.extend(("# The two observations of each investigation","",
                  "All assignments count. Success requires verified progress at level 2 or 3 with no false central claim. "
                  "Both means both independent readings meet that criterion. "
                  "Each workflow has two trials per question, with MathRSI confined to mathematics. "
                  "The two observations of each submission count as one trial.",""))
    section("Progress","Counts in the three success columns give the first reading, the second reading and both. "
            "The four level counts use the lower of the two supported levels. Error counts a false central claim on either reading.",
            "Workflow | Trials | 900 s | Close | Levels at 900 s | Levels at close | Error at close | Agreed top level")
    for arm,label in ARMS.items():
        g,h=([r for r in part if r["arm"]==arm] for part in (early,final))
        successes=lambda rows:"/".join(str(tally(rows,k)) for k in ("first","second","joint"))
        levels=lambda rows:"/".join(str(Counter(x["level"] for x in rows)[i]) for i in range(4))
        emit(label,len(g),successes(g),successes(h),levels(g),levels(h),tally(h,"error"),
             sum(r["level"]==3 and r["joint"] for r in h))
    lines.append("")
    section("Matched pairs","Wins / ties / losses for the first named workflow, paired within question and block. "
            "The last column also withholds credit for prior implications. Each pair with MathRSI uses just two mathematics trials.",
            "Comparison | Both at 900 s | First at close | Second at close | Both at close | Lower supported level | After prior review")
    for a,b in combinations(ARMS,2):
        emit(f"{ARMS[a]} vs {ARMS[b]}",pairs(early,a,b),*(pairs(final,a,b,k) for k in ("first","second","joint","level","advance")))
    lines.append("")
    section("Robustness","Success at closure on both readings. Signed finish requires a matching acknowledged delivery. "
            "Excluding lost commands removes credit for censored activity. The last two contrasts restrict the block. "
            "The host interruption fell on assignment 17 at the beginning of block two.",
            "Comparison | Omit math | Omit physics | Omit engineering | Signed finish | Exclude lost commands | First block | Second block")
    for a,b in (("current","native"),("current","frozen"),("current","auto"),("short","current")):
        emit(f"{ARMS[a]} vs {ARMS[b]}",*(pairs(final,a,b,omit=k) for k in FIELDS),
             pairs(final,a,b,"signed"),pairs(final,a,b,"uncensored"),
             pairs(final,a,b,block=1),pairs(final,a,b,block=2))
    lines.append("")
    section("Reliability and prior evidence","At least one and both repeats count questions with a qualifying advance at closure. "
            "An early success can disappear from the closing submission. The last columns remove prior implications. "
            "Repeating one finding does not establish multiple discoveries.",
            "Workflow | Questions | At least one | Both repeats | Early only | Later only | Earlier advance | Closing advance | Seconds per closing advance")
    for arm,label in ARMS.items():
        rows=[(e,r) for e,r in zip(early,final) if r["arm"]==arm]
        groups=Counter(r["task"] for _,r in rows if r["joint"])
        a=sum(r["advance"] for e,r in rows)
        emit(label,len(rows)//2,len(groups),sum(v==2 for v in groups.values()),
             sum(e["joint"] and not r["joint"] for e,r in rows),sum(not e["joint"] and r["joint"] for e,r in rows),
             sum(e["advance"] for e,r in rows),a,ratio(sum(r["charged_time"] for _,r in rows),a))
    lines.append("")
    section("Resource use","Seconds summed over all assignments, including failures. Measured CPU covers metered children only. "
            "Censored computation costs the full CPU allowance. Without a confirmed finish the full time allowance applies. "
            "Setup, waiting and closing are separate. Neither provider token use nor human effort is in these numbers.",
            "Workflow | Reserved | Open | Charged | CPU | CPU charged | Failed / launched | Setup | Wait | Close")
    for arm,label in ARMS.items():
        rows=[r for r in final if r["arm"]==arm]
        seconds=lambda *keys:[f"{tally(rows,k):.2f}" for k in keys]
        emit(label,tally(rows,"seconds"),*seconds("elapsed","charged_time","measured","charged_cpu"),
             f'{tally(rows,"failures")}/{tally(rows,"launches")}',*seconds("setup","wait","close"))
    lines.append("")
    section("Cost per verified result","Each numerator includes the full arm, with unsuccessful assignments. "
            "The first supported cutoff charges 900 seconds on an early success and 2,700 otherwise. "
            "Its denominator counts success at either observation once. The other columns divide by joint closing successes. "
            "An em dash denotes no successes.",
            "Workflow | Either | First supported cutoff | Closing | Reserved | Observed | Charged | CPU | Charged CPU")
    for arm,label in ARMS.items():
        rows=[r for r in final if r["arm"]==arm]
        first=[e for e in early if e["arm"]==arm]
        any_hit=sum(e["joint"] or r["joint"] for e,r in zip(first,rows))
        n=tally(rows,"joint")
        emit(label,any_hit,ratio(sum(e["cutoff"] if e["joint"] else e["seconds"] for e in first),any_hit),
             n,*(ratio(tally(rows,k),n) for k in ("seconds","elapsed","charged_time","measured","charged_cpu")))
    lines.append("")
    # Descriptive only. Membership comes from the sealed reports and the two readings.
    families = [
        ("math","At least 14 replacements","11 06 22 14 01 02 03 04 13 07 21"),
        ("physics","Span at most six, both partial margins","06 10 11 14 20 15 08 12 04 05"),
        ("physics","Hot target excluded","06 10 11 14 20 15 08 04 05"),
        ("physics","Small-span target excluded","06"),
        ("engineering","At least seven lost links","15 16 06 20 18 17 02 12"),
        ("engineering","Order 50 excluded","15 16 06 20 18 02 12"),
        ("engineering","Order 49 excluded","15 16 06"),
    ]
    section("Repeated findings","Secondary classification after review. Each row counts closing papers supporting "
            "the same implication under the stated premises. A stronger bound also meets the weaker threshold. "
            "The final line counts each row once per workflow. The implications overlap, so the sum is not "
            "a count of discoveries. A dash means the field was not assigned.",
            "Implication | "+" | ".join(ARMS.values())+" | Total")
    covered=set()
    distinct=Counter()
    for field,title,labels in families:
        ids={(field,"paper-"+n) for n in labels.split()}
        hits=Counter(r["arm"] for r in final if r["advance"] and (r["task"],r["label"]) in ids)
        require(sum(hits.values())==len(ids),"Implication missing joint support")
        covered.update(ids)
        distinct.update(hits.keys())
        emit(title,*("—" if arm=="mathrsi" and field!="math" else hits[arm] for arm in ARMS),len(ids))
    require(covered=={(r["task"],r["label"]) for r in final if r["advance"]},"Incomplete classification")
    emit("Different rows reached",*(distinct[arm] for arm in ARMS),len(families))
    lines.append("")
    section("Recorded activity","A recorded engine call starts research or invokes the engine CLI directly. "
            "The file check only tests submission completeness. A ledger match requires the reviewed files and a registered manifest. "
            "No entry here proves that an investigator read a file or used a particular reasoning method.",
            "Workflow | Trials | Trials with calls | Calls | File checks | Saved ledgers | Matching manifests | Git steps | Confirmed finish")
    for arm,label in ARMS.items():
        rows=[r for r in final if r["arm"]==arm]
        git=sum(r["git"] for r in rows) if all(r["git"] is not None for r in rows) else "—"
        emit(label,len(rows),sum(bool(r["calls"]) for r in rows),tally(rows,"calls"),
             tally(rows,"public"),tally(rows,"ledger"),tally(rows,"registered"),git,
             sum(r["stop"]=="participant" for r in rows))
    lines.append("")
    section("All assigned windows","Each paper number links to the observed report and is followed by the two grades. "
            "An exclamation point flags a central error. A question mark indicates an unsupported positive grade. "
            "A missing report is marked with a dash. A ledger match checks the file manifest only. "
            "Slot numbers follow the [frozen order](pins.json).",
            "Slot | Task | Block | Workflow | 900 s | Close | Stop | Time s | CPU s | Commands | Failed | Ledger match")
    for i,(e,r) in enumerate(zip(early,final),1):
        emit(i,r["task"],r["repeat"],ARMS[r["arm"]],grade_text(e),grade_text(r),r["stop"],
             f'{r["elapsed"]:.2f}',f'{r["measured"]:.3f}',r["launches"],r["failures"],int(r["registered"]))
    lines.append("")
    return "\n".join(lines)


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--print", action="store_true", help="Print all tables")
    mode.add_argument("--packet", nargs=2, metavar=("FIELD","DIR"),
                      help="Copy a field's anonymous review inputs into a fresh directory")
    args = parser.parse_args()
    seals = {
        "math": "36451d7cf5d20ebd9ed817a6d1c805b5858af7b84c55437a19a567b63d55612f",
        "physics": "056d785c2b1cf7c594afda739a7b08c04779d3724498c19cf05140ad397687aa",
        "engineering": "471a2d1c61bd5b85cdc5871e694f96e1b182313c369ef8be9d5a4917fa672729",
    }
    for field, key in seals.items():
        base = HERE/"prior"/field
        for line in pinned(base/"SHA256SUMS",key).decode().splitlines():
            member, name = line.split("  ",1)
            pinned(base/name, member)
    result = tables(list(windows()))
    if args.print:
        print(result, end="")
        return
    require(result == (HERE/"results.md").read_text(), "Different accounting or grades")
    if args.packet:
        field, folder = args.packet
        restore(field,Path(folder))
        print("Reconstructed the anonymous",field,"packet in",folder)
    else:
        print("Recomputed 64 observations, 32 closing grades and the registered comparisons.")


if __name__ == "__main__":
    main()
