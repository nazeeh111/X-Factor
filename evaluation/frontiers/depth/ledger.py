"""Record a replay as conditional claims. The mathematical reduction stays explicit."""
import argparse
from contextlib import redirect_stdout
import gzip
from io import StringIO
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay


ASSUME = [
    "The representation, boundary and equality arguments in PROOF.md are valid.",
    "The strict large-generator lemma in rows.md applies when a >= 2m or b >= 3m.",
    "The compiled verifier implements the stated integer subdivision and payment tests.",
]


def objective(end):
    return (f"Check E and characterize equality through depth {end} for numerical semigroups "
            "whose left primitives are exactly m, m+1, a, b in increasing order.")


def statement(group, end):
    scope = f"1 <= q <= {end}" if group == "range" else f"q = {group[1:]}"
    return (f"With exactly m, m+1, a, b as left primitives in order and {scope}, E >= 0. "
            "Equality holds iff rho = 0, q(b-m) < m and i + j(a-m) + k(b-m) are distinct "
            "over all nonnegative triples of degree at most q.")


def group_names(end):
    return [f"q{i}" for i in range(1,end+1)]


def verdict(packet):
    """The parent claims come only from X Factor's checked premises."""
    def reject(detail):
        return dict(status="unresolved",detail=detail)

    end = json.loads((HERE/"through.json").read_text())
    data = replay.records()
    if type(end) is not int or not 1 <= end <= len(data) or packet.get("objective")!=objective(end):
        return reject("Wrong question")
    reply = packet["response"]
    proof = reply.get("certificate")
    if not isinstance(proof,dict) or set(proof)!={"evidence_group"}:
        return reject("Select one proof")
    g = proof["evidence_group"]
    names = group_names(end)
    if g not in names+["range"] or reply.get("claim")!=statement(g,end):
        return reject("Wrong scope")
    provided = packet.get("premises",{})
    if g=="range":
        refs = reply.get("depends_on")
        if (not isinstance(refs,list) or len(refs)!=end or any(type(x) is not int or x<1 for x in refs)
                or len(set(refs))!=end or not isinstance(provided,dict) or set(provided)!=set(map(str,refs))):
            return reject("Missing premise")
        for n,name in zip(refs,names,strict=True):
            value = provided[str(n)]
            if (not isinstance(value,dict) or value.get("status")!="conditional"
                    or value.get("verified_claim")!=statement(name,end) or value.get("assumptions")!=ASSUME):
                return reject("Wrong depth, conclusion or conditions")
    else:
        if "depends_on" in reply or provided:
            return reject("Unexpected premise")
        row = data[names.index(g)]
        with TemporaryDirectory() as root:
            path = Path(root).resolve()
            try:
                replay.restore(row,path)
            except (ValueError, gzip.BadGzipFile, EOFError, zlib.error):
                return reject("Missing or altered certificate data")
            # A failed process is an execution error. Let the host preserve the pending check.
            (path/"verify").symlink_to(HERE/"verify")
            replay.check(path,row)
    return dict(status="conditional", verified_claim=reply["claim"], assumptions=ASSUME,
                detail="Subject to the recorded reduction, row lemma and finite verifier.")


def setup(folder, end):
    folder.mkdir()
    (folder/"proofs").mkdir()
    files = ["ledger.py","replay.py","verify.cpp","PROOF.md","cells.jsonl"]
    for name in files:
        shutil.copyfile(HERE/name, folder/name)
    shutil.copyfile(HERE.parent/"eliahou/adjacent/wide/independent.md", folder/"rows.md")
    (folder/"through.json").write_text(json.dumps(end)+"\n")
    replay.build(folder, "verify")
    groups = {"range":["through.json"]}
    for i,name in enumerate(group_names(end),1):
        file = f"proofs/{i}.proof.gz"
        groups[name] = [file]
        shutil.copyfile(HERE/file,folder/file)
    config = dict(verifier=[sys.executable,"-IBS","ledger.py","--verdict"], memory=False,
                  verifier_scope="claim", knowledge="isolated", timeout=7200,
                  evidence_files=files+["verify","rows.md","through.json"], evidence_groups=groups)
    (folder/"config.json").write_text(json.dumps(config,indent=2)+"\n")


def record(folder, end, exercise):
    sys.path.insert(0,str(HERE.parents[2]))
    import xfactor
    check = replay.require
    run = folder/"run"

    def call(action,*args):
        out = StringIO()
        with redirect_stdout(out):
            xfactor.main([action,*(["--run"] if action=="start" else []), str(run), *map(str,args)])
        return json.loads(out.getvalue())

    setup(folder,end)
    call("start","--native","--steps",end+2,"--config",folder/"config.json",objective(end))
    request = call("next")
    for g in group_names(end)+["range"]:
        response = dict(request_id=request["request_id"],claim=statement(g,end),
                        strategy="Check the parameter cells and keep the analytical premises explicit.",
                        certificate=dict(evidence_group=g), sources=["PROOF.md", "rows.md"])
        if g=="range":
            response["depends_on"] = list(range(1,end+1))
        path = folder/"submission.json"
        path.write_text(json.dumps(response)+"\n")
        request = call("submit",path,*(["--next"] if g!="range" else []))
        print("Submitted",g,flush=True)
    full = call("trace")
    check([r["statement"] for r in full["findings"]]==[statement(g,end) for g in group_names(end)+["range"]]
          and all(r["state"]=="current" and r["status"]=="conditional" and r["assumptions"]==ASSUME
                  for r in full["findings"]), "Wrong condition or receipt")
    check(full["findings"][-1]["depends_on"]==list(range(1,end+1)), "Missing depth link")
    if exercise:
        original = json.loads((run/"state.json").read_text())["history"]
        path = folder/"proofs/2.proof.gz"
        saved = path.read_bytes()
        path.write_bytes(gzip.compress(b".\n",mtime=0))
        affected = call("trace","--impact")
        check(affected["counts"]=={"current":end-1,"stale":1,"blocked":1},"Unexpected impact")
        bad = call("retest","--claims")
        check(bad["rechecked"]==[2] and bad["counts"]=={"current":end-1,"unresolved":1,"blocked":1}
              and {r["attempt"] for r in bad["findings"]}==set(range(1,end+1))-{2}, "Spurious result")
        # Repackage identical proof bytes. A changed file digest requires a new range check.
        path.write_bytes(gzip.compress(gzip.decompress(saved),mtime=17))
        fixed = call("retest","--attempt",end+1,"--claims")
        check(fixed["rechecked"]==[2,end+1] and fixed["counts"]=={"current":end+1}, "Missed propagation")
        path.write_bytes(saved)
        again = call("retest","--claims")
        check(again["rechecked"]==[2,end+1] and again["counts"]=={"current":end+1}
              and original==json.loads((run/"state.json").read_text())["history"], "Changed original")
        print("A broken subdivision withdrew two findings. Both repairs rechecked exactly those two.")
    print("Current conditional statements",end+1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",nargs="?",type=Path,help="New local directory to keep")
    parser.add_argument("--through",type=int)
    parser.add_argument("--exercise",action="store_true",help="Exercise a correction inside a disposable copy")
    args = parser.parse_args()
    n = len(replay.records())
    end = n if args.through is None else args.through
    if not (2<=end<=n) or bool(args.folder)==args.exercise:
        parser.error("Choose a new directory or --exercise and a depth between 2 and "+str(n))
    if args.exercise:
        with TemporaryDirectory() as tmp:
            record(Path(tmp).resolve()/"project",end,True)
    else:
        record(args.folder.resolve(),end,False)


if __name__=="__main__":
    if sys.argv[1:]==["--verdict"]:
        print(json.dumps(verdict(json.load(sys.stdin))))
    else:
        main()
