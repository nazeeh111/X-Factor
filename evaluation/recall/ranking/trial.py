"""Measure ranking changes on two previously published native evidence collections."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
TRANSFER=HERE.parent/"transfer"
sys.path[:0]=[str(TRANSFER),str(HERE.parent)]
import build,compare,confirm,grade,run
from grade import ensure,dump

SOURCE="integrations/prior_findings.py"
REVISION="f1801333d14b6131206203b9fbe180c6029c36e6"
# Each ablation changes the ranking in its own isolated copy. No runtime switches.
REMOVALS={
    "literal":[("    words = [SMALL_COUNTS.get(w, w) for w in words]\n","")],
    "equal_phrases":[(" + sum(a.isdecimal() for a, _ in phrases)","")],
    "once":[("1/3 if compare else .8","1/3 if compare else 2.")],
    "strict_note":[("anchored or len(observed) >= 2","anchored"),("and not overlap\n","and len(overlap) < 2\n")],
    "strict_diagnostic":[("not labelled and not query & anchors","not query & anchors")],
    "previous_intent":[(r'|recheck|"',r'|recheck"'),(r'r"discrepanc\w*|inconsistent|breakdown|break down)\b"',r'r")\b"')],
    "no_title_weight":[("subject | direct | premise | retired","direct | premise | retired"),
                       ("+ value(focus & subject)","+ len(focus & subject) / 3")],
}
CANDIDATES=("previous","lexical","revision",*REMOVALS)


def read(folder):
    with gzip.open(folder/"packets.json.gz","rt") as f:
        return json.load(f)


def catalogue(label):
    return build.read((TRANSFER/"cases" if label=="transfer" else HERE.parent/"confirmation")/"catalogue.json")


def sources(work,development):
    versions=run.runtimes(work)
    ensure({k:run.reader_hash(v) for k,v in versions.items()}==build.read(TRANSFER/"pins.json"),"Baseline identity")
    trees=dict(previous=versions["current"],lexical=versions["lexical"])
    data=((build.ROOT/SOURCE).read_bytes() if development else
          subprocess.check_output(["git","show",REVISION+":"+SOURCE],cwd=build.ROOT))
    for key in ("revision",*REMOVALS):
        folder=work/key
        shutil.copytree(trees["previous"],folder)
        code=data.decode("utf-8")
        for before,after in REMOVALS.get(key,[]):
            ensure(code.count(before)==1,"Ambiguous or missing ablation in "+key)
            code=code.replace(before,after)
        compile(code,SOURCE,"exec")
        (folder/SOURCE).write_text(code)
        trees[key]=folder
    hashes={k:run.reader_hash(t) for k,t in trees.items()}
    ensure(len(hashes)==len(set(hashes.values()))==len(CANDIDATES),"Repeated reader")
    return trees,hashes


def bank(label,work,writer):
    home=work/label
    home.mkdir()
    project=home/"project"
    env=build.clean(home)
    if label=="transfer":
        build.SOURCE=TRANSFER/"cases"
        data=run.seal(build.SOURCE,(TRANSFER/"commitment.sha256").read_text().split()[0])
    else:
        build.SOURCE=HERE.parent/"confirmation"
        data=build.control()
    _,archive=build.cases(project,writer,data,env)
    loc=confirm.locators(data,project/"research-runs")
    states=[dump(build.read(archive/q["id"]/"state.json")).encode() for q in data["questions"]]
    return project,env,states,loc,data

def order(label,rep):
    names=list(CANDIDATES)
    random.Random(194221+(label=="transfer")).shuffle(names)
    return names if rep==0 else names[::-1]


def tally(data,packets):
    questions=data["questions"]
    key=grade.catalogue(data)
    return [grade.assess(q,leads,key) for q,leads in zip(questions,packets,strict=True)]


def collect(dest,development,check_live):
    dest.mkdir()
    with TemporaryDirectory() as td:
        root=Path(td).resolve()
        trees,hashes=sources(root,development)
        writer=root/"record"
        compare.extract(writer,"record")
        build.check_runtime(writer,"record")
        results={}
        times=dict(readers=hashes,blocks=[])
        for dataset in ("transfer","confirmation"):
            started=run.clock()
            project,env,states,loc,data=bank(dataset,root,writer)
            times[dataset]=[v-u for u,v in zip(started,run.clock())]
            investigations=confirm.inventory(project)
            result=results[dataset]={}
            for rep in range(2):
                idx=list(range(len(states)))
                random.Random(10912+rep).shuffle(idx)
                for key in order(dataset,rep):
                    packets,cost=run.observe(trees[key],project,env,states,idx,loc)
                    ensure(confirm.inventory(project)==investigations and run.reader_hash(trees[key])==hashes[key],
                           "Changed reader or project")
                    ensure(dump(result.setdefault(key,packets))==dump(packets),"Unstable on different order")
                    rows=tally(data,packets)
                    scored=grade.summary(data["questions"],rows)
                    times["blocks"].append(dict(catalogue=dataset,rep=rep,reader=key,**cost))
                    print(dataset,rep,key,*(scored[k] for k in ("first","complete","references","matched",
                                                              "abstained","unsafe")),
                          sum(r["packet_bytes"] for r in cost["logs"]),flush=True)
                    (dest/"timings.json").write_text(dump(times)+"\n")
                    (dest/"packets.json.gz").write_bytes(gzip.compress(dump(results).encode(),mtime=0))
            if check_live:
                # Verify that the complete working runtime gives the same scientific records.
                observed,cost=run.observe(build.ROOT,project,env,states,list(range(len(states))),loc)
                ensure(dump(observed)==dump(result["revision"]),"Installed selection differs from isolated ranking")
                ensure(confirm.inventory(project)==investigations,"Working reader changed an investigation")
                (dest/(dataset+"-live.json")).write_text(dump(cost)+"\n")


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("destination",type=Path)
    cli.add_argument("--development",action="store_true",help="Use the working source file")
    cli.add_argument("--check-live",action="store_true",help="Also compare this checkout on both catalogues")
    args=cli.parse_args()
    collect(args.destination,args.development,args.check_live)
