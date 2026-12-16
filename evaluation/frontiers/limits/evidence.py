"""Join blind scientific reviews to revalidated trial evidence. No paper code is executed."""
import gzip
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from evaluation.frontiers.limits import bench
from evaluation.frontiers.followups.observations import (chronology, digest, pinned, qualifies, require, resources,
                                                       science, timeline)

OUT=HERE/"results"
SEAL="da498d2bb8faa4c73bef00b6a35b906e0df32ae6e0f464a4891b95a3ab9e4857"


def compressed(name, key):
    path=OUT/(name+".gz")
    require(not path.is_symlink() and path.is_file(),name)
    with gzip.open(path,"rb") as fh:
        data=fh.read(64*1024*1024+1)
    require(len(data)<=64*1024*1024 and digest(data)==key,"Archive mismatch "+name)
    return data


def grades(task,role,seal):
    directory=OUT/role/task
    rows=pinned(directory/"SHA256SUMS",seal).decode().splitlines()
    reviewed=set()
    for line in rows:
        key,name=line.split("  ",1)
        require(re.fullmatch("[a-zA-Z0-9_][a-zA-Z0-9_.-]*",name) and name not in reviewed,"Invalid member")
        pinned(directory/name,key)
        reviewed.add(name)
    require({"verify.py","grades.json","REVIEW.md"}<=reviewed,"Missing review files")
    result=json.loads((directory/"grades.json").read_bytes())
    for label,g in result.items():
        require(re.fullmatch(r"paper-[0-9]{2}",label) and set(g)=={"level","verified","central_error","reason"}
                and type(g["level"]) is int and g["level"] in range(4) and type(g["central_error"]) is bool
                and type(g["verified"]) is bool and isinstance(g["reason"],str) and g["reason"].strip()
                and (g["level"]>0 or not g["verified"]),"Invalid review")
    return result


def restore(task, dest):
    """Recreate only the evidence a blind reviewer could inspect, omitting grades and trial identity."""
    require(task in bench.TASKS, "Unknown field")
    index = json.loads(pinned(HERE/"release.json", SEAL))
    manifest = pinned(OUT/(task+"-evidence.json"), index[task]["evidence"])
    articles = json.loads(manifest)
    require(not dest.exists(), "Choose an unused destination")
    dest.mkdir()
    for name, expected in articles.items():
        rel = Path(name)
        require(not rel.is_absolute() and ".." not in rel.parts, "Invalid input path")
        if rel.parts[0] == "support":
            data = bench.question(task) if rel.name == "question.md" else (HERE/task/rel.name).read_bytes()
        elif rel.name == "paper.txt":
            data = (rel.parts[0]+"\n").encode()
        else:
            data = pinned(OUT/task/name, expected)
        require(digest(data) == expected, "Changed paper component")
        target = dest/name
        target.parent.mkdir(exist_ok=True, parents=True)
        with target.open("xb") as stream:
            stream.write(data)
    (dest/"evidence.json").write_bytes(manifest)
    (dest/"review.md").write_bytes(pinned(OUT/"review.md",index["brief"]))


def papers(task,keys):
    inventory=json.loads(pinned(OUT/(task+"-evidence.json"),keys["evidence"]))
    for name in bench.inputs(task):
        data=bench.question(task) if name=="question.md" else (HERE/task/name).read_bytes()
        require(inventory.pop("support/"+name)==digest(data),"Different scientific support")
    return inventory,grades(task,"first",keys["first"]),grades(task,"second",keys["second"])


def label_result(r,label,cutoff,obs,ledger,packet,known):
    task=r["plan"]["task"]
    inventory,one,two=packet
    require(label in one and label in two,"Missing or repeated reading")
    require(inventory.pop(label+"/paper.txt")==digest((label+"\n").encode()),"Wrong anonymous label")
    pair=[one.pop(label),two.pop(label)]
    witness=science(obs)
    require(not (obs or {}).get("error") or not witness,"Invalid observation")
    folder = OUT/task/label
    require(not folder.is_symlink() and not any(p.is_symlink() for p in folder.rglob("*")),
            "Linked evidence")
    require(bench.desks.inventory(folder)==witness,"Scientific evidence changed")
    for path,sha in witness.items():
        require(inventory.pop(label+"/"+path)==sha,"Mismatch in reviewed paper")
    report="report.md" in witness
    require(report or all(g["level"]==0 for g in pair),"Missing paper given credit")
    files=(obs or {}).get("artifacts",{})
    require(("run/state.json" in files)==(ledger is not None),"Missing ledger extraction")
    registered=bool(witness and any(v["files"]==witness and v["status"]=="unresolved"
                     and v["detail"]=="Manifest matches. Independent scientific review remains pending."
                     for v in ledger or ()))
    usage = r["usage"]["commands"]
    a,b=[bool(qualifies(g,r)) for g in pair]
    joint=a and b
    level=min(g["level"] if g["verified"] else 0 for g in pair)
    return dict(r["plan"],cutoff=cutoff,observed=(obs or {}).get("time"),report=report,label=label,
                first=a,second=b,joint=joint,level=level,error=any(g["central_error"] for g in pair),
                readings=pair,signed=joint and r["stop"]=="participant",
                uncensored=joint and not r["usage"]["censored"],advance=joint and label not in known,
                registered=registered,ledger=ledger is not None,
                calls=sum(k in {"submit","research","engine"} for k in usage),
                public=usage.count("public"),**resources(r))


def cutoffs(r, rejected):
    record = rejected.pop(r["plan"]["id"], None)
    if not record:
        return timeline(r)

    # The observer rejected one finish while reading the delivered directory.
    # Check every recorded cost and the later manifest. Neither cutoff earns credit.
    done, previous, _ = chronology(r)
    require(done and r["stop"] == "invalid" and r["invalid"] == ["Delivery changed"]
            and r["accepted"] is None and r["delivery"] is None, "Unrecognized dispute")
    log = r["meter"].encode()
    require(previous == b"".join(log.splitlines(keepends=True)[:-1]), "Unexplained missing log")
    latest = r["frames"][-1]["artifacts"]
    submitted = {**latest, "events.jsonl": digest(log)}
    ready = record["ready"]
    require(json.loads(log[len(previous):])["elapsed"] <= ready <= r["duration_s"], "Late finish")
    manifest = json.dumps(dict(files=submitted, ready=ready), sort_keys=True).encode()
    require(digest(manifest) == record["manifest"],
            "Changed disputed manifest")
    return [None, None]


def windows():
    pins=bench.pins()
    index=json.loads(pinned(HERE/"release.json",SEAL))
    pinned(HERE/"pins.json", index["protocol"])
    pinned(OUT/"review.md",index["brief"])
    material=json.loads(compressed("materials.json",index["materials"]))
    rows=[json.loads(raw) for raw in compressed("windows.jsonl",index["windows"]).splitlines()]
    require([r["plan"] for r in rows]==bench.matrix(),"Changed schedule")
    require(set(material)=={r["materials"] for r in rows},"Missing or unexpected runtime")
    panels={task:papers(task,index[task]) for task in bench.TASKS}
    require(all(a["utc_ns"]<b["utc_ns"] for a,b in zip(rows,rows[1:])),"Changed opening order")
    opened=[]
    for r in rows:
        time=r["utc_ns"]
        opened=[last for last in opened if last>time]
        require(len(opened)<4,"Concurrent budget exceeded")
        opened.append(time+round(r["duration_s"]*1e9))
        plan=r["plan"]
        require(len(r["labels"])==len(r["registrations"])==2,"Expected both cutoffs")
        initial=material[r["materials"]]
        require(bench.stage.digest_map(initial)==r["materials"],"Runtime fingerprint")
        bench.audit(plan,initial,pins)
        cuts=cutoffs(r,index["rejected"])
        task=plan["task"]
        for limit,label,obs,ledger in zip((plan["first"],plan["seconds"]),r["labels"],cuts,r["registrations"],strict=True):
            yield label_result(r,label,limit,obs,ledger,panels[task],index[task]["implied"])
    require(len(rows)==32 and not index["rejected"] and not any(any(v) for v in panels.values()),"Unmatched paper or grade")
