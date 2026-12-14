"""Prepare the native records, then query each committed reader without a key."""
import argparse
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import resource

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent)]

import build
import compare
import confirm
import grade

VERSIONS = {
    "notes": build.NOTES,
    "weighted":"4bcf314d7c5535d35acba550a093986843f04422",
    "current":"6df27b3b82a8ef9de46d0bb8327409e66a057b96",
}
READERS = (*VERSIONS,"lexical")


def runtimes(work):
    result = {}
    for label,revision in VERSIONS.items():
        tree = work/label
        tree.mkdir()
        archive = subprocess.check_output(["git","archive",revision,*compare.RUNTIME],cwd=build.ROOT)
        subprocess.run(["tar","-xf","-"],cwd=tree,input=archive,check=True)
        if label=="notes":
            build.check_runtime(tree,label)
        result[label] = tree
    tree = work/"lexical"
    shutil.copytree(result["current"],tree)
    source = tree/"integrations/prior_findings.py"
    cutoff = "    # Measure selectivity over eligible statements"
    prefix,_,tail = source.read_text().partition(cutoff)
    grade.ensure(cutoff not in tail and tail.endswith("    return include_context_match(leads)\n"),
                 "Ranking boundary changed")
    shutil.copyfile(HERE/"lexical.py",tree/"integrations/lexical.py")
    source.write_text(prefix+"    from integrations.lexical import select\n"
                      "    return select(candidates,objective,note_text,terms,WORD,claim_scope)\n")
    result["lexical"] = tree
    return result


def reader_hash(tree):
    inventory = {str(p):h for p,h in confirm.inventory(tree).items()}
    from hashlib import sha256
    return sha256(grade.dump(inventory).encode()).hexdigest()


def normalise(packet, ids, files):
    """Map an exact random request to its attempt only after a successful match."""
    grade.ensure(isinstance(packet,list), "Malformed reader output")
    for item in packet:
        if isinstance(item,dict):
            if "request_id" in item:
                item["request_id"] = ids.get(item["request_id"],"<unknown>")
            if "record" in item:
                item["record"] = files.get(item["record"],"<unknown>")
    return packet


def observe(tree, project, env, states, order, loc):
    inputs = b"".join(states[i]+b"\n" for i in order)
    ids = {r["request"]:r["id"] for r in loc.values()}
    files = {source:Path(source).parent.name for source,_ in loc}
    grade.ensure(len(ids)==len(loc) and len(set(ids.values()))==len(loc), "Identifier collision")
    start = perf_counter()
    lines = subprocess.check_output([sys.executable,"-IBS",build.HERE/"lookup.py",tree],
                                    input=inputs,cwd=project,env=env,timeout=900).splitlines()
    elapsed = perf_counter()-start
    logs = [None]*len(states)
    packets = [None]*len(states)
    for i, line in zip(order,lines,strict=True):
        packet, wall, cpu = json.loads(line)
        size = len(grade.dump(packet).replace(str(project/"research-runs"),"<store>").encode())
        packets[i] = normalise(packet,ids,files)
        logs[i] = dict(cpu_ns=cpu,wall_ns=wall,packet_bytes=size)
    return packets,dict(elapsed_s=elapsed,logs=logs)


def clock():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return perf_counter(),usage.ru_utime+usage.ru_stime


def seal(folder, checksum):
    grade.ensure(compare.digest(folder/"SHA256SUMS") == checksum, "Catalogue commitment")
    files = []
    for line in (folder/"SHA256SUMS").read_text().splitlines():
        h,name = line.split("  ")
        grade.ensure(name in ("README.md","catalogue.json","controls.py","oracle.py"),"Unexpected source")
        path = folder/name
        grade.ensure(not path.is_symlink() and compare.digest(path) == h, "Sealed content changed")
        files.append(name)
    grade.ensure(sorted(files)==["README.md","catalogue.json","controls.py","oracle.py"],"Missing files")
    subprocess.run([sys.executable, "-IBS", folder/"controls.py"],cwd=folder,check=True)
    return build.read(folder/"catalogue.json")


def run(out, dry, blocks):
    out.mkdir()
    start = clock()
    if dry:
        data = build.control()
    else:
        build.SOURCE = HERE/"cases"
        data = seal(build.SOURCE,(HERE/"commitment.sha256").read_text().split()[0])
    key = grade.catalogue(data)
    with TemporaryDirectory() as td:
        work = Path(td).resolve()
        home = work/"home"
        home.mkdir()
        project = home/"project"
        env = build.clean(home)
        readers = runtimes(work)
        pins = {k:reader_hash(t) for k,t in readers.items()}
        grade.ensure(pins == build.read(HERE/"pins.json"),"Reader inventory")
        writer = work/"record"
        compare.extract(writer,"record")
        build.check_runtime(writer,"record")
        _,archive = build.cases(project,writer,data,env)
        original = confirm.inventory(project)
        loc = confirm.locators(data,project/"research-runs")
        questions = data["questions"]
        states = [grade.dump(build.read(archive/q["id"]/"state.json")).encode() for q in questions]
        result = {}
        indexes = {}
        prep = [v-u for u,v in zip(start,clock())]
        costs = dict(dry=dry,versions=pins,build_wall_s=prep[0],build_child_cpu_s=prep[1],measurements=[])
        for rep,rotation in enumerate(compare.SEQUENCE[:blocks]):
            order = list(range(len(states)))
            random.Random(14831+rep).shuffle(order)
            for j in rotation:
                label = READERS[j]
                tree = readers[label]
                packets, cost = observe(tree, project, env, states, order, loc)
                grade.ensure(confirm.inventory(project)==original and reader_hash(tree)==pins[label],
                             "Project or reader changed during evaluation")
                grade.ensure(grade.dump(result.setdefault(label,packets)) == grade.dump(packets),
                             "Order-dependent response")
                grades = [grade.assess(q,p,key) for q,p in zip(questions,packets,strict=True)]
                report = grade.summary(questions,grades)
                if dry and label=="notes":
                    previous = build.read(build.HERE/"native/outcomes.json")["notes"]["rows"]
                    grade.ensure([r["observed"] for r in previous]==[r["observed"] for r in grades],
                                 "The archived reader failed to reconstruct its former rankings")
                costs["measurements"].append(dict(rep=rep,label=label,**cost))
                indexes[label] = report
                for name,body in (("packets",result),("times",costs),("counts",indexes)):
                    (out/(name+".json")).write_text(grade.dump(body)+"\n")
                print(rep,label,report,flush=True)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination",type=Path)
    p.add_argument("--dry",action="store_true",help="Use the public preceding corpus")
    p.add_argument("--blocks", type=int, choices=(1,4), default=4)
    args = p.parse_args()
    run(args.destination,args.dry,args.blocks)
