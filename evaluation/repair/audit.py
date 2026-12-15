"""Additional checks fixed after the blinded experiment. No revision of its scores."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import Ledger, clock, confirm, fill, observations, read, require, spent
from measure import FIELDS, inputs
from verify import statement

# Independent review predictions, made without the timed traces.
MISSING = {"math":[1,2], "science":[1], "engineering":[1]}
RESTORED = {"math":[1,2], "science":[1], "engineering":[1,2]}
ADDED = {"math":15, "science":16, "engineering":11}


def closure(field, trace):
    rows = {r["attempt"]:r for r in trace["findings"]}
    current = [4, *range(7, 14 if field=="engineering" else 10)]
    status = {k:v["state"] for k,v in rows.items()}
    expected = {i:("current" if i in current else "stale" if i in MISSING[field]
                   else "unresolved" if i==5 else "blocked") for i in range(1,21)}
    require(len(rows)==len(trace["findings"]) and expected==status, "Wrong verdict at the break")
    require(trace["rechecked"]==[4,5] and trace["unavailable"]==MISSING[field], "Wrong retests")
    require(rows[4]["status"]=="partial" and rows[5]["status"]=="unresolved"
            and rows[4]["recheck"]==1 and rows[5]["recheck"]==2, "Wrong recheck binding")
    return current


def refuse(operation,*args):
    try:
        operation(*args)
    except ValueError:
        return
    raise AssertionError("Incorrect receipt passed")


def pins(root, model, state, trace, values):
    """Independently reconstruct current file and dependency pins for these partial claims."""
    def digest(v):
        return sha256(json.dumps(v, sort_keys=True, separators=(",",":"), allow_nan=False).encode()).hexdigest()
    latest = {r["attempt"]:k for k,r in enumerate(state.get("rechecks",[]),1)}
    ids, claims = {}, {}
    nodes = {n["id"]:n for n in model["nodes"]}
    links = 0
    for item in trace["findings"]:
        if item["state"]!="current":
            continue
        pos = item["attempt"]
        original = state["history"][pos-1]
        reply = original["response"]
        cert = reply["certificate"]
        name = cert["node"]
        node = nodes[name]
        require(name not in ids and latest.get(pos)==item.get("recheck"), "Wrong locator")
        result = (state["rechecks"][latest[pos]-1] if pos in latest else original)["check"]
        data = ["verify.py","independent.py","brief.md","graph.json"]
        if node["group"]:
            data.append("observations/"+node["group"]+".json")
        expected = {p:sha256((root/p).read_bytes()).hexdigest() for p in data}
        require(result["evidence_sha256"]==item["evidence_sha256"]==expected, "Wrong evidence digest")
        require(reply["request_id"]==item["request_id"] and digest(cert)==item["certificate_sha256"]
                and type(cert["value"]) is int and cert["value"]==values[name]
                and cert["evidence_group"]==(node["group"] or "_definition"), "Changed submission")
        required = [ids[n] for n in node["parents"]]
        edges = {str(k):claims[k] for k in required}
        require(reply.get("depends_on",[])==item["depends_on"]==required
                and result.get("dependency_sha256",{})==item.get("dependency_sha256",{})==edges,
                "Wrong incoming pin")
        verified = statement(model["field"],node,values[name])
        require(result["verified_claim"]==item["statement"]==verified and result["status"]=="partial",
                "Wrong claim")
        fields = {"status":"partial","verified_claim":verified,"evidence_sha256":expected}
        if edges:
            fields["dependency_sha256"]=edges
        claims[pos]=digest([reply["request_id"],cert,fields])
        require(item["claim_sha256"] == claims[pos], "Wrong statement digest")
        ids[name]=pos
        links+=len(required)
    require(ids.keys()==nodes.keys(),"Not every node is current")
    return links


def recover(desk, field, case, first, answer):
    """Stop after saving the reply, then construct a new client for that request."""
    checkpoint = desk.run/"response.json"
    trigger = desk.root/"pause"
    trigger.touch()
    node=case["nodes"][0]
    packet = desk.call("next")
    value = answer(field,node["id"],first[node["group"]],{})
    try:
        desk.submit(packet,field,node,value,{},False)
    except subprocess.CalledProcessError as err:
        require(err.returncode==75, "Wrong interruption")
    else:
        raise ValueError("Expected temporary verifier failure")
    require(checkpoint.is_file() and not desk.state()["history"],"No saved reply")
    reply = read(checkpoint)
    require(reply["request_id"]==packet["request_id"],"Lost request")
    trigger.unlink()
    client = Ledger(desk.root)
    client.call("drive")
    written = client.state()["history"]
    require(not checkpoint.exists() and len(written)==1 and written[0]["response"]==reply,
            "Incomplete or duplicated recovery")
    return client


def check_field(root, field, case, key, brief, proposer, checker):
    start = clock()
    nodes = case["nodes"]
    first = observations(case,"00")
    both = observations(case,"11")
    desk = Ledger(root)
    wrapped = root.parent/"intermittent.py"
    # The pause simulates a transient process failure only. The scientific
    # computation is unchanged, and the installed file stays fixed throughout.
    wrapped.write_bytes(checker.read_bytes()+b"\nfrom pathlib import Path\nif Path('pause').exists(): raise SystemExit(75)\n")
    desk.install(field,case,first,wrapped,brief)
    desk = recover(desk,field,case,first,proposer)
    require(fill(desk,field,nodes,first,proposer,desk.call("trace"))==19,"Lost first result")
    confirm(desk,field,nodes,key["00"])
    original = desk.state()
    desk.refresh(both)
    changed = desk.call("trace","--impact")
    absent = case["revisions"][0]["group"]
    desk.refresh(both,absent)
    missing = desk.call("trace","--impact")
    labels = {item["attempt"]:item["unavailable_inputs"] for item in missing["noncurrent"]
              if "unavailable_inputs" in item}
    wanted = {i:["observations/"+absent+".json"] for i,row in enumerate(nodes,1) if row["group"]==absent}
    require(labels==wanted and missing!=changed, "Missing and changed inputs conflated")
    for item in missing["noncurrent"]:
        item.pop("unavailable_inputs",None)
    require(missing==changed,"Unexpected change in diagnostic")
    mid = desk.call("retest")
    valid = closure(field,mid)
    bad = deepcopy(mid)
    a,b = bad["findings"][3:5]
    a["state"],b["state"]=b["state"],a["state"]
    refuse(closure,field,bad)
    desk = Ledger(root)
    desk.refresh(both)
    restored = desk.call("retest")
    require(restored["rechecked"]==RESTORED[field],"Unexpected restoration")
    require(fill(desk,field,nodes,both,proposer,restored)==ADDED[field],"Wrong repair size")
    digest = confirm(desk,field,nodes,key["11"])
    state = desk.state()
    require(original["history"]==state["history"][:20],"Prior evidence changed")
    trace = desk.call("trace")
    graph = read(root/"graph.json")
    links = pins(root,graph,state,trace,key["11"])
    for kind in ("evidence_sha256","dependency_sha256"):
        altered = deepcopy(trace)
        target = next(r[kind] for r in reversed(altered["findings"]) if r["state"]=="current" and r.get(kind))
        target[next(iter(target))] = "0"*64
        refuse(pins,root,graph,state,altered,key["11"])
    return dict(field=field,missing=labels,independent=valid,rechecked=mid["rechecked"],
                repaired=restored["rechecked"],links=links,added=ADDED[field],digest=digest,cost=spent(start))


if __name__=="__main__":
    bank,answers,brief=inputs(HERE/"cases",HERE/"replication")
    sys.path.insert(0,str(HERE/"cases"))
    from compute import answer
    for name in sys.argv[1:] or FIELDS:
        with TemporaryDirectory() as temp:
            report=check_field(Path(temp).resolve()/"book",name,bank[name],answers[name],brief,
                               answer,HERE/"replication/independent.py")
            print(json.dumps(report,sort_keys=True),flush=True)
