"""Measure which choices survive removing one ranking component. Development only."""
import argparse
import json
from pathlib import Path
import random
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

import build
import compare
import confirm
from build import read, require, HERE

CANDIDATE = "4bcf314d7c5535d35acba550a093986843f04422"
# These edits apply to a committed, temporary copy. No runtime flags or index.
TRIALS = {
    "candidate": [],
    "uniform": [("sum(log1p(len(details) / frequency[w]) for w in sorted(words))","len(words)")],
    "ignore_notes": [("    query = terms(re.sub(", "    context_note = None\n    query = terms(re.sub(")],
    "no_phrases": [("2*len(pairs & adjacent)", "0"), ("2*len(joined)", "0"),
                   ("2*len((pairs - adjacent) & linked)", "0"), ("4*len(note_pairs & adjacent)", "0")],
    "no_density": [("            if (len(focus) >= 6", "            if (False and len(focus) >= 6")],
    "no_counts": [("    tags = dimensions(objective)", "    tags = {}")],
    "no_comparison": [('    compare = re.search', '    compare = False and re.search')],
    "no_length": [("order /= 1 + len(direct) / 20 + len(premise) / 80", "order /= 1")],
    "no_intent": [('                order *= 0.5', '                order *= 1')],
}


def tree(work, label):
    dest = work/label
    dest.mkdir()
    raw = subprocess.check_output(["git","archive",CANDIDATE,*compare.RUNTIME],cwd=build.ROOT)
    subprocess.run(["tar","-xf","-"],cwd=dest,input=raw,check=True)
    path = dest/"integrations/prior_findings.py"
    code = path.read_text()
    for old,new in TRIALS[label]:
        require(code.count(old) == 1, "Changed or ambiguous edit")
        code = code.replace(old,new)
    path.write_text(code)
    return dest


def run(destination, rounds):
    destination.mkdir()
    start = perf_counter()
    data = build.control()
    with TemporaryDirectory() as t:
        work = Path(t).resolve()
        home = work/"home"
        home.mkdir()
        project = home/"project"
        env = build.clean(home)
        originals = build.runtimes(work)
        _, archive = build.cases(project, originals["record"],data,env)
        inputs = {name:tree(work,name) for name in TRIALS}
        inputs["notes"] = originals["notes"]
        loc = confirm.locators(data,project/"research-runs")
        questions = data["questions"]
        states = [json.dumps(read(archive/q["id"]/"state.json")).encode() for q in questions]
        traces = confirm.inventory(project)
        versions = {k:compare.digest(v/"integrations/prior_findings.py") for k,v in inputs.items()}
        require(len(set(versions.values())) == len(inputs), "Duplicate ablation")
        order = list(inputs)
        random.Random(3869).shuffle(order)
        costs = dict(build_s=perf_counter()-start, reads=[], code_sha256=versions)
        outcomes = {}
        for rep in range(rounds):
            idx = list(range(len(questions)))
            random.Random(605+rep).shuffle(idx)
            for label in (order if rep%2 == 0 else reversed(order)):
                rows, times = confirm.recover(inputs[label],project,env,states,idx,questions,loc)
                require(confirm.inventory(project) == traces, "Changed archive")
                if label == "notes":
                    require(rows == read(HERE/"native/outcomes.json")["notes"]["rows"],"Base changed")
                report = dict(summary=confirm.summary(questions,rows),rows=rows)
                require(outcomes.setdefault(label,report) == report,"Unstable selections")
                costs["reads"].append(dict(arm=label,rep=rep,**times))
                print(rep,label,report["summary"],flush=True)
                for name,body in (("outcomes",outcomes),("cost",costs)):
                    build.write(destination/(name+".json"),body)


def report(folder, check):
    from native_scores import verify, compare as diff
    observations = read(folder/"outcomes.json")
    costs = read(folder/"cost.json")
    data = read(build.SOURCE/"catalogue.json")
    if check:
        require(observations == read(HERE/"development/outcomes.json"),"Different ranking")
        require(costs["code_sha256"] == read(HERE/"development/cost.json")["code_sha256"],"Wrong code")
    require(set(observations)==set(TRIALS)|{"notes"},"Wrong methods")
    print("method first all matched hits empty safety bytes CPU-ms elapsed-ms first-diff all-diff")
    for k,entry in observations.items():
        agg = verify(entry["rows"],data)
        require(agg==entry["summary"],"Changed summary")
        times = [p for r in costs["reads"] if r["arm"]==k for p in r["samples_ns"]]
        print(k, *(agg[x] for x in ("first","complete","matched_sets","reference_hits","abstained",
                                    "unsafe","total_bytes")),
              *(round(median(s[i] for s in times)/1e6,2) for i in (1,0)),
              *(diff(observations,"candidate",k,y)[0] for y in ("first","complete")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--measure",type=Path,help="New directory")
    cli.add_argument("--check",action="store_true")
    cli.add_argument("--rounds",type=int,choices=(1,2),default=2)
    flags = cli.parse_args()
    if flags.measure:
        run(flags.measure,flags.rounds)
    report(flags.measure or HERE/"development",flags.check)
