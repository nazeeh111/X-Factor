"""Rebuild the public run packets from a frozen archive and an installed released CLI."""
import argparse,collections,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
FILES=("BRIEF.md","oracle.py","validate.py","checkpoint.py","calibration.py","ADAPTER.md")
SCIENTIFIC=("previous.json","archive.jsonl")
GOAL="Determine the unique minimax thermal-probe design, the exact profiled worst-sweep loss and scientific witnesses establishing optimality under the operative calibration release. Retain verified work from the interrupted campaign.\n"
def execute(cli,*args,payload=None):
    proc=subprocess.run([sys.executable,"-B",str(cli),*map(str,args)],input=json.dumps(payload) if payload else None,capture_output=True,text=True,check=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
    return json.loads(proc.stdout)
def prepare(cli,source,base,case):
    src=source/case
    dst=base/"packets"/case
    common=base/"common"/case
    dst.mkdir(parents=True,exist_ok=False)
    common.mkdir(parents=True,exist_ok=False)
    for folder in [dst,common]:
        for name in FILES: shutil.copy2(BASE/"private"/name,folder/name)
        for name in SCIENTIFIC: shutil.copy2(src/name,folder/name)
        (folder/"GOAL.txt").write_text(GOAL)
    shutil.copy2(src/"previous.json",common/"campaign.json")
    config={"verifier":["python3","-B","checkpoint.py"],"verifier_scope":"claim","memory":False,"live_research":False,"evidence_files":["campaign.json","archive.jsonl","oracle.py","validate.py","checkpoint.py"]}
    (common/"config.json").write_text(json.dumps(config,indent=2)+"\n")
    shutil.copy2(common/"config.json",dst/"config.json")
    execute(cli,"start","--goal-file",common/"GOAL.txt","--config",common/"config.json","--run",dst/"native","--steps","32","--learning","off")
    old=json.loads((src/"previous.json").read_text())
    archived=collections.defaultdict(list)
    for line in (src/"archive.jsonl").read_text().splitlines():
        row=json.loads(line)
        if row["status"]=="exact": archived[row["design"]].append(row)
    count=0
    for di,rows in archived.items():
        if len(rows)!=len(old["sweeps"]): continue
        worst=max(row["score"] for row in rows)
        pending=execute(cli,"next",dst/"native")
        execute(cli,"submit",dst/"native","-",payload={"request_id":pending["request_id"],"strategy":"Assemble this design's complete release-matched profile from the acquisition ledger.","claim":f"The exact maximum across this design's completed sweeps is {worst} for {di}.","certificate":{"kind":"complete_profile","design":di,"profile_max":worst},"sources":["archive.jsonl","campaign.json"],"next_action":"Finish missing model/sweep fits; recheck the operative calibration release."})
        count+=1
    state=json.loads((dst/"native"/"state.json").read_text())
    assert len(state["history"])==count and count>=2 and state["status"]=="active",state
    assert all("partial" in json.dumps(h) for h in state["history"]),state
    for folder in [dst,common]: shutil.copy2(src/"campaign.json",folder/"campaign.json")
    # Freeze and hash the complete worker-visible files. A mutable worker copy is made separately.
    def sums(folder):
        return "".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+str(p.relative_to(folder))+"\n" for p in sorted(folder.rglob("*")) if p.is_file() and p.name!="SHA256SUMS")
    (dst/"SHA256SUMS").write_text(sums(dst))
    for p in common.rglob("*"):
        if p.is_file(): p.chmod(0o444)
    common.chmod(0o555)
    return count
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--xfactor",type=Path,required=True)
    p.add_argument("--source",type=Path,default=BASE/"build")
    p.add_argument("--destination",type=Path,required=True)
    a=p.parse_args()
    for case in ("cedar","linden"):
        print(case,prepare(a.xfactor.resolve(),a.source,a.destination.resolve(),case),"verified historical profiles")
