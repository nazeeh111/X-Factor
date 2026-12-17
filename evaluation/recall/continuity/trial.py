"""Compare four readers on new native investigations. No answers in the reader arguments."""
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
SUITE=HERE.parent
TRANSFER=SUITE/"transfer"
sys.path[:0]=[str(HERE),str(TRANSFER),str(SUITE)]
import build,compare,confirm,run,grade,qualify
from grade import ensure,dump

REVISION="f1801333d14b6131206203b9fbe180c6029c36e6"
METHODS=("previous","lexical","revision","qualified")
SELECTOR="integrations/prior_findings.py"
BOUND=("continuity/author.md","continuity/protocol.md","continuity/qualify.py","continuity/trial.py",
       "transfer/run.py","transfer/grade.py","transfer/lexical.py","transfer/pins.json","lookup.py",
       "native_verifier.py","build.py","compare.py","confirm.py","pins.json","confirm-pins.json")


def readers(work):
    previous=run.runtimes(work)
    ensure({k:run.reader_hash(v) for k,v in previous.items()}==build.read(TRANSFER/"pins.json"),
           "Changed baselines")
    current=work/"pinned"
    current.mkdir()
    raw=subprocess.check_output(["git","archive",REVISION,*compare.RUNTIME],cwd=build.ROOT)
    subprocess.run(["tar","-xf","-"],input=raw,cwd=current,check=True)
    trees=dict(previous=previous["current"],lexical=previous["lexical"])
    root=trees["revision"]=work/"revision"
    shutil.copytree(trees["previous"],root)
    shutil.copyfile(current/SELECTOR,root/SELECTOR)
    new=trees["qualified"]=work/"qualified"
    shutil.copytree(root,new)
    selector=new/SELECTOR
    code=selector.read_text()
    ensure(code.count("def related_findings(")==1,"Selector boundary")
    code=code.replace("def related_findings(","def retrieve(")
    selector.write_text(code+'''

def related_findings(peers,objective,*args,context_note=None,**kwargs):
    from integrations.qualify import retain
    leads=retrieve(peers,objective,*args,context_note=context_note,**kwargs)
    return retain(objective,context_note[1] if context_note else "",leads)
''')
    shutil.copyfile(HERE/"qualify.py",new/"integrations/qualify.py")
    return trees,current


def commitment(trees,current):
    return dict(methods={k:run.reader_hash(v) for k,v in trees.items()},host=run.reader_hash(current),
                sources={n:compare.digest(SUITE/n) for n in BOUND},
                manual=compare.digest(current/"CLI.md"),revision=REVISION)


def check_output(packets,data):
    key=grade.catalogue(data)
    grades=[grade.assess(q,p,key) for q,p in zip(data["questions"],packets,strict=True)]
    return grade.summary(data["questions"],grades)


def shape(data):
    questions=data["questions"]
    runs=data["runs"]
    ids=[r["id"] for r in runs]+[a["id"] for r in runs for a in r["attempts"]]+[q["id"] for q in questions]
    ensure(len(set(ids))==len(ids),"Duplicate ID")
    labels={q["domain"] for q in questions}
    ensure(len(labels)==5 and {r["domain"] for r in runs}==labels,"Wrong domains")
    for label in labels:
        group=[q for q in questions if q["domain"]==label]
        bank=[r for r in runs if r["domain"]==label]
        shared={x["id"] for r in bank if r["share"] for x in r["attempts"]}
        ensure(len(group)==20 and sum(not q["targets"] for q in group)==5
               and sum(len(q["targets"])>=2 for q in group)>=5,"Question mix")
        ensure(all(set(q["targets"])<=shared and len(set(q["targets"]))==len(q["targets"])<=3
                   for q in group),"Invalid target")


def loop(dest,work,trees,current,pins,data):
    home=work/"home"
    home.mkdir()
    env=build.clean(home)
    project=home/"project"
    writer=work/"record"
    compare.extract(writer,"record")
    build.check_runtime(writer,"record")
    _,archive=build.cases(project,writer,data,env)
    inventory=confirm.inventory(project)
    loc=confirm.locators(data,project/"research-runs")
    states=[dump(build.read(archive/q["id"]/"state.json")).encode() for q in data["questions"]]
    yield None
    packets={}
    for rep,indices in enumerate(compare.SEQUENCE):
        order=list(range(len(states)))
        random.Random(73031+rep).shuffle(order)
        for j in indices:
            name=METHODS[j]
            results,meter=run.observe(trees[name],project,env,states,order,loc)
            ensure(confirm.inventory(project)==inventory and run.reader_hash(trees[name])==pins["methods"][name],
                   "Modified evidence or reader")
            ensure(dump(packets.setdefault(name,results))==dump(results),"Order changed results")
            (dest/"packets.json.gz").write_bytes(gzip.compress(dump(packets).encode(),mtime=0))
            yield dict(method=name,rep=rep,summary=check_output(results,data),**meter)
    for query,leads,new in zip(data["questions"],packets["revision"],packets["qualified"],strict=True):
        expected=qualify.retain(query["objective"],query.get("note") or "",leads)
        ensure(dump(expected)==dump(new),"Filter changed the payload")
    observed,cost=run.observe(current,project,env,states,list(range(len(states))),loc)
    ensure(confirm.inventory(project)==inventory and run.reader_hash(current)==pins["host"]
           and dump(observed)==dump(packets["revision"]),"Full runtime changed selection")
    yield dict(method="parity",rep=4,summary=check_output(observed,data),**cost)


def measure(dest,dry):
    start=run.clock()
    with TemporaryDirectory() as temp:
        work=Path(temp).resolve()
        trees,current=readers(work)
        pins=commitment(trees,current)
        if dest is None:
            print(json.dumps(pins,indent=2,sort_keys=True))
            return
        ensure(pins==build.read(HERE/"pins.json"),"Changed design")
        dest.mkdir()
        build.SOURCE=(TRANSFER if dry else HERE)/"cases"
        checksum=(build.SOURCE.parent/"commitment.sha256").read_text().split()[0]
        data=run.seal(build.SOURCE,checksum)
        if not dry:
            shape(data)
        observations=loop(dest,work,trees,current,pins,data)
        ensure(next(observations) is None,"Initialization")
        measurement=dict(readers=pins,dry=dry,preparation=[b-a for a,b in zip(start,run.clock())],runs=[])
        for row in observations:
            measurement["runs"].append(row)
            (dest/"timings.json").write_text(dump(measurement)+"\n")
            print(row["rep"],row["method"],row["summary"],flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("destination",nargs="?",type=Path)
    parser.add_argument("--dry",action="store_true",help="Use the exposed third catalogue")
    args=parser.parse_args()
    measure(args.destination,args.dry)
