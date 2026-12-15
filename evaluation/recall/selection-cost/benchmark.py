"""Replay selections with and without checking unrelated, registered files."""
from argparse import ArgumentParser
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
BANK = HERE.parent/"interference/cases"
ROOT = HERE.parents[2]
sys.path.insert(0,str(ROOT))
import xfactor
from integrations import prior_findings

BASE = "09be260a0e94e15a3fa0e7ebf541c155e180f6b1"
FROZEN = "0c3e8468278f0c3de637b9c26179eb06ffc42ca90be188ebd087bbd280a09a5b"
ORACLE = "d31a7944b5ddbf8cd56eab063c514f7eb845a446f2f3735904e339b02dbafd27"
DATA = "2023ca05efba393f338b721b69ce3aed8cb1021a72cf21e277311b0d345e62fe"
LAYOUTS = ("groups","shared")
METHODS = ("original","screen")


def need(condition, why):
    if not condition:
        raise ValueError(why)


def raw(data):
    return json.dumps(data,separators=(",",":"),ensure_ascii=False).encode()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def module(file, expected):
    need(digest(file)==expected, "Unexpected source")
    spec = spec_from_file_location(file.stem, file)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make(root, layout, bank, oracle):
    """Build the actual local reader inputs. No claims about registration time."""
    folders = root/"research-runs"
    reader = folders/"current"
    reader.mkdir(parents=True)
    xfactor.save(reader/"state.json",dict(config=dict(knowledge="project"),history=[],objective="Continue."))
    sizes = {}
    allowed = set()
    for run in bank["runs"]:
        d = folders/run["id"]
        d.mkdir()
        shutil.copyfile(BANK/"oracle.py", d/"oracle.py")
        data = {}
        history, changes, groups = [], [], {}
        common = ["oracle.py"] + (["data.json"] if layout=="shared" else [])
        for i,prior in enumerate(run["attempts"],1):
            key,c = prior["id"],prior["certificate"]
            info = oracle._INPUTS[key]
            data[key] = [info,oracle._PROFILES[info[0]]]
            if layout=="groups":
                (d/(key+".json")).write_bytes(raw(data[key]))
                groups[key] = [key+".json"]
            proof = dict(entry=key,value=c)
            if layout=="groups":
                proof["evidence_group"] = key
            reply = dict(request_id=key,certificate=proof,sources=["Provided observations"])
            a,b = [oracle.verdict(key,c,revised=flag) for flag in (False,True)]
            need(a==prior["check"] and b==prior.get("updated",a),"Oracle disagreement")
            history.append(dict(check=a,response=reply))
            if "updated" in prior:
                changes.append(dict(check=b,attempt=i,revision=0))
            if run["share"]:
                allowed.add((run["id"],i))
        if layout=="shared":
            (d/"data.json").write_bytes(raw(data))
        for p in d.iterdir():
            sizes[d,p.name]=p.stat().st_size
        config = dict(knowledge="project" if run["share"] else "isolated",
                      verifier=["unused"],evidence_files=common)
        if groups:
            config["evidence_groups"]=groups
        for entry in [*history,*changes]:
            target = entry if "response" in entry else history[entry["attempt"]-1]
            key = target["response"]["request_id"]
            entry["check"]["evidence_sha256"]=xfactor.evidence_snapshot(d,common+groups.get(key,[]))
        xfactor.save(d/"state.json",dict(config=config,cwd=str(d),objective=run["objective"],
                                         history=history,rechecks=changes))
    need(len(allowed)==80,"Wrong bank size")
    return reader, sizes, allowed


def read(reader, browser, counter, **options):
    state = xfactor.restore_state(xfactor.read_record(reader/"state.json"))
    peers = xfactor.peer_records(reader,state,local_only=True)
    snapshots = {}

    def receipt(peer,i):
        counter["receipts"] += 1
        return xfactor.attempt_receipt(peer,i,snapshots)
    return browser(peers,receipt,**options)


def challenges(reader, browsers, allowed):
    refs = []
    def ask(**opts):
        a,b = [read(reader,fn,{"receipts":0},**opts) for fn in browsers.values()]
        need(raw(a)==raw(b),"Different replies")
        return a
    for page in range(1,5):
        result = ask(page=page)
        need(result["matches"]==80 and result["pages"]==4,"Missing pages")
        refs.extend(x["ref"] for g in result["runs"] for x in g["findings"])
    needed = set()
    for pos in range(0,80,3):
        for item in ask(pick=refs[pos:pos+3]):
            needed.add((Path(item["record"]).parent.name,item["attempt"]))
    need(needed==allowed and len(set(refs))==80,"Lost, private or duplicate entry")
    need(ask(query="NoMatchingTerm43838")["matches"]==0,"Unrelated finding")
    chosen = ask(pick=[refs[0]])[0]
    record = Path(chosen["record"])
    original = record.read_bytes()
    i = chosen["attempt"]
    evidence = record.parent/"oracle.py"
    baseline = evidence.read_bytes()

    def gone():
        for fn in browsers.values():
            try:
                read(reader,fn,{"receipts":0},pick=[refs[0],refs[-1]])
            except ValueError as exc:
                need("unavailable" in str(exc),"Unexpected refusal")
            else:
                raise ValueError("Accepted changed reference")

    evidence.write_bytes(baseline+b"\n")
    gone()
    # The temporary copy never executes any of these files.
    evidence.rename(record.parent/"offline")
    gone()
    evidence.write_bytes(baseline)
    for what in ("proof","note","withdrawn"):
        state = json.loads(original)
        entry = state["history"][i-1]
        if what=="proof":
            entry["response"]["certificate"]["value"] += 1
        elif what=="note":
            state["user_context"]=[dict(applies_to_attempt=i,text="Check the units.")]
        else:
            check = dict(status="unresolved",detail="Withdrawn in control",
                         evidence_sha256=entry["check"]["evidence_sha256"])
            state["rechecks"].append(dict(check=check,attempt=i,revision=0))
        xfactor.save(record,state)
        gone()
    record.write_bytes(original)
    need(ask(pick=[refs[0]])[0]==chosen,"Did not recover after restoration")
    return refs


def jobs(questions, refs):
    for q in questions:
        yield "search",dict(query=(q["objective"]+" "+q.get("note","")).strip())
    for i in range(0,len(refs),3):
        yield "pick",dict(pick=refs[i:i+3])
    yield "pick",dict(pick=refs[-1:])
    for term in ("lower ruling", "lamp", "border", "junction"):
        yield "literal",dict(query=term,literal=True)
    for page in range(1,5):
        yield "list",dict(page=page)


def clock():
    return time.process_time_ns(),time.monotonic_ns()


def elapsed(start):
    end = clock()
    return dict(cpu_ns=end[0]-start[0], wall_ns=end[1]-start[1])


def pair(reader, sizes, methods, record, action, out):
    received = {}
    print(raw(dict(**record,event="start",order=list(methods))).decode(),file=out,flush=True)
    original = xfactor.evidence_snapshot
    failed = False
    payloads = []
    for name, fn in methods.items():
        m = dict(receipts=0,hashed=0,hashed_bytes=0)

        def meter(path,files):
            now = original(path,files)
            m["hashed"] += len(now)
            m["hashed_bytes"] += sum(sizes[path,f] for f in now)
            return now

        xfactor.evidence_snapshot = meter
        start = clock()
        try:
            packet = raw(read(reader,fn,m,**action))+b"\n"
        except Exception as ex:
            m.update(elapsed(start),error=type(ex).__name__)
            print(record,name,str(ex)[:160],file=sys.stderr)
            failed = True
        else:
            m.update(elapsed(start),returned=len(packet))
            payloads.append(packet)
        finally:
            xfactor.evidence_snapshot = original
        received[name] = m
    matched = not failed and payloads[0]==payloads[1]
    print(raw(dict(**record,event="end",results=received,match=matched)).decode(),file=out,flush=True)
    return matched


def benchmark(out, root, pilot):
    original = root/"earlier.py"
    original.write_bytes(subprocess.check_output(["git","show",BASE+":integrations/prior_findings.py"],cwd=ROOT))
    browsers = dict(original=module(original,FROZEN).browse,screen=prior_findings.browse)
    oracle = module(BANK/"oracle.py",ORACLE)
    need(digest(BANK/"catalogue.json")==DATA,"Changed case")
    bank = json.loads((BANK/"catalogue.json").read_bytes())
    failure = 0
    for layout in LAYOUTS:
        start = clock()
        reader,sizes,allowed = make(root/layout,layout,bank,oracle)
        refs = challenges(reader,browsers,allowed)
        plan = list(jobs(bank["questions"],refs))
        need(len(plan)==100,"Unexpected requests")
        print(raw(dict(layout=layout,event="setup",records=len(refs),**elapsed(start))).decode(),file=out,flush=True)
        for block in range(2):
            # Paired methods alternate. Each pair reverses order in block two.
            for index in (range(100) if not block else reversed(range(100))):
                if pilot and index not in (0,50,64,91,92,99):
                    continue
                kind,action = plan[index]
                header = dict(layout=layout,block=block,index=index,kind=kind)
                arms = dict(reversed(list(browsers.items()))) if (index+block)%2 else browsers
                failure += not pair(reader,sizes,arms,header,action,out)
        print("Completed",layout,flush=True)
    need(failure==0,"Different responses or failures")


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--pilot",action="store_true")
    opts = cli.parse_args()
    with TemporaryDirectory() as d, opts.output.open("x") as stream:
        benchmark(stream,Path(d).resolve(),opts.pilot)
