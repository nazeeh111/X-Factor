"""Measure both delayed-responder cases through the same independent CLI test."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import resource
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unittest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE="fa4d58f879067b2b6cc365119ba1319fb23b43f0"
DIRECT="2b48fc733453f4b984532ec6df2ad133e82cbdb3"
CASES=("test_resume_after_published_answer","test_resume_while_responder_is_still_working")
READERS=("process","direct")
FILES=("research","xfactor.py","integrations/mailbox.py","tests/test_mailbox_config.py")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def now():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return monotonic(), r.ru_utime+r.ru_stime


def schedule(rounds):
    for i in range(rounds):
        for j,case in enumerate(CASES if i%2==0 else CASES[::-1]):
            for reader in (READERS if (i//2+j)%2==0 else READERS[::-1]):
                yield i,case,reader


def one(engine,case,timeout):
    sys.path[:0]=[str(engine/"tests"),str(engine)]
    import test_mailbox_config as test
    require(test.ENGINE==engine,"Wrong installed reader")
    trial=test.MailboxConfig(case)
    setup=trial.setUp
    def configure():
        setup()
        if timeout!=trial.settings["timeout"]:
            trial.settings["timeout"]=timeout
            trial.config.write_text(json.dumps(trial.settings))
    trial.setUp=configure
    result=unittest.TestResult()
    start=now()
    trial.run(result)
    wall,cpu=[t-s for t,s in zip(now(),start)]
    require(result.testsRun==1 and not result.skipped,"Did not execute")
    transcript=" ".join(message for _,message in result.failures+result.errors)
    issue=None if result.wasSuccessful() else (
        "timeout" if "timed out" in transcript or "TimeoutExpired" in transcript else
        "unpublished" if "not enough values to unpack" in transcript and "first_path" in transcript else
        "test_error" if result.errors else "assertion")
    print(json.dumps(dict(verified=result.wasSuccessful(),issue=issue,
                          wall_s=wall,child_cpu_s=cpu,timeout=trial.settings["timeout"],
                          code={name:sha256((engine/name).read_bytes()).hexdigest() for name in FILES})))


def measure(dest,rounds,timeout,current):
    with TemporaryDirectory() as temp,dest.open("x") as out:
        def extract(revision):
            folder=Path(temp).resolve()/revision
            folder.mkdir()
            archive=subprocess.check_output(["git","archive",revision,"research","xfactor.py","research_policy.py",
                                             "integrations","catalog","examples/plug-in","tests/test_mailbox_config.py"],cwd=ROOT)
            subprocess.run(["tar","-xf","-"],input=archive,cwd=folder,check=True)
            return folder
        base=extract(BASE)
        candidate=ROOT if current else extract(DIRECT)
        # Use the identical test harness and responder settings against each reader.
        test="tests/test_mailbox_config.py"
        (base/test).write_bytes((candidate/test).read_bytes())
        for i,case,reader in schedule(rounds):
            engine=base if reader=="process" else candidate
            payload=subprocess.check_output([sys.executable,"-IBS",__file__,"--worker",case,"--engine",engine,"--timeout",str(timeout)])
            row=dict(json.loads(payload),trial=i,case=case,method=reader)
            print(json.dumps(row,sort_keys=True),file=out,flush=True)
            print(i,case,reader,row["issue"] or "verified",round(row["wall_s"],3),flush=True)


def report(path,timeout):
    rows=[json.loads(line) for line in path.read_text().splitlines()]
    require(len(rows) in (4,16) and [(r["trial"],r["case"],r["method"]) for r in rows]==
            list(schedule(len(rows)//4)),"Incomplete schedule")
    versions={}
    for r in rows:
        require(r["timeout"]==timeout and all(0<r[f]<float("inf") for f in ("wall_s","child_cpu_s")),"Times")
        require(r["issue"] in (None,"timeout","test_error","assertion","unpublished") and
                r["verified"] is (r["issue"] is None),"Invalid classification")
        require(versions.setdefault(r["method"],r["code"])==r["code"],"Code change")
    for name in FILES:
        require((versions["process"][name]==versions["direct"][name])==
                (name in ("research","tests/test_mailbox_config.py")),"Unmatched sources")
    for reader in READERS:
        group=[r for r in rows if r["method"]==reader]
        count=sum(r["verified"] for r in group)
        print(reader,"verified",count,"of",len(group), "timeouts",sum(r["issue"]=="timeout" for r in group))
        for field in ("wall_s","child_cpu_s"):
            x=[r[field] for r in group]
            print(field,"median",median(x),"total",sum(x),"per verified",sum(x)/count if count else None)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--worker",choices=CASES)
    cli.add_argument("--engine",type=Path)
    cli.add_argument("--measure",type=Path)
    cli.add_argument("--rounds",type=int,choices=(1,4),default=4)
    cli.add_argument("--timeout",type=float,choices=(1.5,5.),default=1.5)
    cli.add_argument("--current",action="store_true",help="Test the working tree against the earlier revision")
    args=cli.parse_args()
    if args.current and not args.measure:
        cli.error("--current requires --measure")
    if args.worker:
        one(args.engine,args.worker,args.timeout)
    else:
        if args.measure:
            measure(args.measure,args.rounds,args.timeout,args.current)
        report(args.measure or HERE/("observations.jsonl" if args.timeout==1.5 else "longer.jsonl"),args.timeout)
