"""Freeze prompts, meter one constrained decision at a time and regrade offline."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import resource
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grade import assess, catalogue, dump, ensure

WEIGHTS = "7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa"
ARMS = ("notes", "current", "lexical")
LABELS = "ABCD"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def subset(questions):
    groups = defaultdict(list)
    for i,q in enumerate(questions):
        code = digest(dump([q["objective"], q.get("note", "")]))
        groups[q["domain"], bool(q["targets"])].append((code,q["id"],i))
    domains = sorted({domain for domain,_ in groups})
    for domain in domains:
        for positive,n in ((True,4),(False,2)):
            picks = sorted(groups[domain,positive])[:n]
            ensure(len(picks) == n, "Not enough questions")
            for _,_,i in picks:
                yield i


def prompt(q, leads, order):
    options = []
    for item in leads:
        e = item["evidence"]
        kind = item.get("kind", e["historical_status"]).replace("_"," ")
        text = f"{item['objective']} [{kind}] {item['prior_claim']}"
        if e.get("assumptions"):
            text += " Under " + dump(e["assumptions"])
        options.append(text)
    ensure(len(options) <= 3, "Too many leads")
    options.extend(["Unavailable."]*(3-len(options)))
    options.append("No relevant record.")
    question = q["objective"]
    if q.get("note"):
        question += "\nLatest note — " + q["note"]
    listing = "\n".join(f"{c}. {options[i]}" for c,i in zip(LABELS,order,strict=True))
    ensure("<|" not in question+listing, "Embedded control token")
    return ("<|im_start|>system\nChoose one research record relevant to the question and latest note. "
            "If none applies, choose No relevant record. Never choose an unavailable option. "
            "Output one letter only, A, B, C or D.<|im_end|>\n"
            f"<|im_start|>user\n{question}\n{listing}<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n\n</think>\n\n")


def design(data, packets):
    jobs = []
    for index in subset(data["questions"]):
        q = data["questions"][index]
        for arm in ARMS:
            leads = packets[arm][index]
            for rotation in range(4):
                order = [(i+rotation)%4 for i in range(4)]
                text = prompt(q, leads, order)
                plan = dict(id=q["id"], reader=arm, order=order, prompt_sha256=digest(text))
                jobs.append((plan,text,index))
    ensure(len({dump(plan) for plan,_,_ in jobs}) == len(jobs), "Duplicate prompt plan")
    return sorted(jobs, key=lambda job: digest(dump(job[0])))


def measure(job, executable, weights):
    plan, text, _ = job
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.perf_counter()
    try:
        p = subprocess.run([executable,weights],input=text,text=True,capture_output=True,timeout=300)
        code,raw = p.returncode,p.stdout
    except subprocess.TimeoutExpired:
        code,raw = 124,""
    except OSError as ex:
        code,raw = 125,str(ex.errno)
    elapsed = time.perf_counter()-start
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(plan=plan, exit=code, raw=raw, wall=elapsed,
                cpu=after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime)


def decode(row):
    if row["exit"] or row["wall"]>300:
        return None,None
    try:
        n,*values = row["raw"].split()
        count = int(n)
        logits = list(map(float,values))
        if 1 <= count <= 1024 and len(logits)==4 and all(map(math.isfinite,logits)):
            return max(range(4),key=logits.__getitem__),count
    except ValueError:
        pass
    return None,None


def checked(jobs, file):
    records = []
    if file.exists():
        for i,line in enumerate(file.read_text().splitlines()):
            row = json.loads(line)
            ensure(i<len(jobs) and dump(row["plan"]) == dump(jobs[i][0]), "Wrong sequence or input")
            ensure(type(row["exit"]) is int and isinstance(row["raw"],str) and
                   all(type(row[k]) in (float,int) and math.isfinite(row[k]) and row[k]>=0
                       for k in ("cpu","wall")), "Malformed receipt")
            records.append(row)
    return records


def correctness(question,leads,key):
    # Reject a contaminated packet even if a single clean record was selected.
    clean = not assess(question,leads,key)["unsafe"]
    return [clean and i<len(leads) and assess(question,[leads[i]],key)["first"]
            for i in range(3)] + [clean and not question["targets"]]


def replay(data,packets,records):
    key = catalogue(data)
    jobs = design(data,packets)
    rows = defaultdict(list)
    for (plan,_,index),row in zip(jobs,records,strict=True):
        ensure(dump(row["plan"]) == dump(plan), "Received another observation")
        arm = plan["reader"]
        q = data["questions"][index]
        leads = packets[arm][index]
        good = correctness(q,leads,key)
        letter,tokens = decode(row)
        choice = None if letter is None else plan["order"][letter]
        baseline = good[0] if leads else good[3]
        rows[arm].append(dict(id=q["id"], domain=q["domain"], positive=bool(q["targets"]),
            baseline=baseline, fixed_a=good[plan["order"][0]],
            letter=LABELS[letter] if choice is not None else "-", choice=choice,
            selected=choice is not None and good[choice], abstained=choice == 3,
            blank=choice is not None and len(leads)<=choice<3, tokens=tokens,
            cpu=row["cpu"], wall=row["wall"]))
    return rows


def report(rows):
    output = {}
    for arm,decisions in rows.items():
        blocks = defaultdict(list)
        for row in decisions:
            blocks[row["id"]].append(row)
        ensure(all(len(group)==4 for group in blocks.values()), "Incomplete rotation")
        correct = sum(r["selected"] for r in decisions)
        cpu = sum(r["cpu"] for r in decisions)
        tokens = sum(r["tokens"] or 0 for r in decisions)
        totals = dict(correct=correct, attempts=len(decisions), input_tokens=tokens,
                      unmetered=sum(r["tokens"] is None for r in decisions),
                      labels=dict(Counter(r["letter"] for r in decisions)),
                      cpu=cpu,wall=sum(r["wall"] for r in decisions),
                      cpu_per_correct=cpu/correct if correct else None,
                      tokens_per_correct=tokens/correct if correct else None,
                      disagreement=sum(len({r["choice"] for r in group})>1 for group in blocks.values()))
        for label,positive in (("positive",True),("negative",False)):
            part = [r for r in decisions if r["positive"]==positive]
            pairs = [(bool(group[0]["baseline"]), all(r["selected"] for r in group))
                     for group in blocks.values() if group[0]["positive"]==positive]
            totals[label] = dict(questions=len(pairs), first=sum(x for x,y in pairs),
                                 all_four=sum(y for x,y in pairs),
                                 gains=sum(y and not x for x,y in pairs),
                                 losses=sum(x and not y for x,y in pairs),
                                 **{k:sum(r[k] for r in part) for k in
                                    ("fixed_a","selected","abstained","blank")})
        output[arm] = totals
    return output


def controls(jobs,data,packets):
    # The first displayed option and the original first record are different policies.
    def fixture(plan,letter):
        values = ["0"]*4
        values[letter] = "1"
        return dict(plan=plan,raw="100 "+" ".join(values),exit=0,cpu=1.,wall=1.)
    a = [fixture(plan,0) for plan,_,_ in jobs]
    fixed = report(replay(data,packets,a))
    for row in fixed.values():
        ensure(row["correct"]==sum(row[k]["fixed_a"] for k in ("positive","negative")),
               "Label bias score")
        ensure(not (row["positive"]["all_four"] or row["negative"]["all_four"]),
               "A constant label passed every rotation")
    raw = []
    for plan,_,index in jobs:
        pos = 0 if packets[plan["reader"]][index] else 3
        raw.append(fixture(plan,plan["order"].index(pos)))
    for row in report(replay(data,packets,raw)).values():
        ensure(not row["disagreement"],"Order control")
        for label in ("positive","negative"):
            test = row[label]
            ensure(test["first"]==test["all_four"] and test["gains"]==test["losses"]==0, "Rank control")
    for bad in ("-1 1 2 3 4","100 1 2 3 nan","200 1","1025 0 1 2 3","bad"):
        ensure(decode(dict(raw=bad,exit=0,wall=1.))==(None,None), "Malformed logits")
    ensure(decode(dict(raw="1 3 4 4 0",exit=0,wall=1.))==(1,1),"Tie order")
    ensure(decode(dict(raw="1 3 4 4 0",exit=0,wall=301.))==(None,None),"Deadline")
    print("Rank, position, tie, deadline and malformed-output controls passed on",len(jobs),"prompts.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("packets",type=Path)
    p.add_argument("observations",type=Path,nargs="?")
    p.add_argument("--executable",type=Path)
    p.add_argument("--weights",type=Path)
    p.add_argument("--rows",type=Path)
    p.add_argument("--dry",action="store_true",help="Public preceding corpus for control tests only")
    args = p.parse_args()
    source = HERE.parent/"confirmation" if args.dry else HERE/"cases"
    data = json.loads((source/"catalogue.json").read_bytes())
    packets = json.loads(args.packets.read_bytes())
    jobs = design(data,packets)
    controls(jobs,data,packets)
    if args.dry:
        ensure(not (args.executable or args.observations), "Dry run is for controls")
        return
    ensure(args.observations and len(jobs)==288, "Missing observation path or incomplete design")
    records = checked(jobs,args.observations)
    if args.executable:
        ensure(args.weights and args.executable.is_file(), "Supply classifier and weights")
        h = hashlib.sha256()
        with args.weights.open("rb") as file:
            for buf in iter(lambda:file.read(1048576),b""):
                h.update(buf)
        ensure(h.hexdigest()==WEIGHTS,"Model bytes changed")
        for i in range(len(records),len(jobs)):
            row = measure(jobs[i],args.executable.resolve(),args.weights.resolve())
            with args.observations.open("a") as file:
                print(dump(row),file=file,flush=True)
            print(i+1,row["exit"],flush=True)
        records = checked(jobs,args.observations)
    rows = replay(data,packets,records)
    if args.rows:
        args.rows.write_text(dump(rows)+"\n")
    print(json.dumps(report(rows),indent=2))


if __name__=="__main__":
    main()
