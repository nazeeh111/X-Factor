"""Replay the public extract of the live run, including its changed convention."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import digest,prepare,CONFIG,need,s
from claims import OBJECTIVE,P3


def run(work,reply,premises):
    packet=dict(objective=OBJECTIVE,response=reply,premises=premises)
    output=subprocess.check_output([sys.executable,"-IBS","contacts/claims.py"],input=json.dumps(packet).encode(),
                                   cwd=work)
    v=json.loads(output)
    if v["status"]=="partial":
        v.pop("detail")
    return v


def receipt(work,old,known,parents,data):
    """Require exact input files and the scientific fields of the original verdict."""
    config=s.archive.read(work/CONFIG)
    response=old["response"]
    cert=response["certificate"]
    need(old["certificate_sha256"]==digest(cert),"Different submitted value")
    need(response.get("depends_on",[])==parents,"Different premises")
    item=old["check"]
    filenames=config["evidence_groups"][cert["evidence_group"]]
    stamped={k:sha256((work/k).read_bytes()).hexdigest() for k in filenames}
    need(stamped==item["evidence_sha256"],"Group digest")
    premises={str(k):known[k]["check"] for k in parents}
    saved={k:v for k,v in item.items() if k not in ("dependency_sha256","evidence_sha256")}
    check=run(work,response,premises)
    need(check==saved,"Checker verdict differs")
    need(item.get("dependency_sha256",{})=={str(k):known[k]["claim_sha256"] for k in parents},
         "Changed premise endorsement")
    fields={**item,"evidence_sha256":{**data["shared"],**stamped}}
    if check["status"]=="unresolved":
        need("claim_sha256" not in old,"Withdrawal credited")
    else:
        need(digest([response["request_id"],cert,fields])==old["claim_sha256"],"Different claim")
    return check


def main():
    data=s.archive.read(HERE/"trace.json")
    need(data["objective_sha256"]==P3 and data["rounds"]==18,"Wrong original objective or budget")
    known={r["attempt"]:r for r in data["attempts"]}
    need(list(known)==list(range(3,9)) and len(data["attempts"])==6,"Different submission sequence")
    def stage(name,states,budget,checked):
        observed=data["observations"][name]
        need(observed==dict(states={str(i):state for i,state in enumerate(states,3)},
                            rechecked=checked,remaining=budget),"Phase "+name)
    stage("before-grid",["current"]*4,12,[])
    stage("changed-grid",["current","current","stale","blocked"],12,[])
    middle=["current","current","unresolved","blocked"]
    stage("retested-grid",middle,12,[5])
    for name in ("after-grid","unchanged-grid"):
        stage(name,middle+["current","current"],10,[])
    with TemporaryDirectory() as tmp:
        work=Path(tmp)/"source"
        prepare(work,"stored")
        cfg=s.archive.read(work/CONFIG)
        need(data["shared"]=={k:sha256((work/k).read_bytes()).hexdigest() for k in cfg["evidence_files"]},
             "Different shared inputs")
        receipt(work,known[3],known,[],data)
        receipt(work,known[4],known,[],data)
        receipt(work,known[5],known,[3,4],data)
        receipt(work,known[6],known,[5],data)
        (work/"contacts/layout.json").write_text('"expanded"\n')
        old=data["withdrawal"]
        need(old["response"]==known[5]["response"] and old["attempt"]==5 and old["recheck"]==2
             and known[3]["recheck"]==1,"Missing or replaced original")
        receipt(work,old,known,[3,4],data)
        receipt(work,known[7],known,[3,4],data)
        receipt(work,known[8],known,[7],data)
        # A supplied answer or text cannot replace the missing scientific premise.
        for parents in ([],[3],[4],[3,3]):
            v=run(work,known[7]["response"],{str(i):known[k]["check"] for i,k in enumerate(parents,3)})
            need(v["status"]=="unresolved","Accepted an incomplete comparison")
        for change in ("statement","assumptions","answer","type","grid"):
            prior=deepcopy(known[7]["check"])
            response=deepcopy(known[8]["response"])
            cert=response["certificate"]
            if change=="statement":
                prior["verified_claim"]+="."
            elif change=="assumptions":
                prior["assumptions"].pop()
            elif change=="answer":
                cert["sufficient"]=True
            elif change=="type":
                cert["sufficient"]=0
            else:
                cert["grid"]="stored"
            v=run(work,response,{"7":prior})
            need(v["status"]=="unresolved","Accepted altered "+change)
    print("Six live submissions, the withdrawal and nine counterexamples replayed.")


if __name__=="__main__":
    main()
