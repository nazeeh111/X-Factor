from pathlib import Path
from collections import Counter
import copy, random, json, hashlib, sys
from oracle import stamp, predict, digest, evaluate
from reference import fit
ROOT = Path(__file__).resolve().parents[1]
def save(path,data):
    path.write_text(json.dumps(data,indent=2)+"\n")
def make(name,seed):
    dst=ROOT/"build"/name
    dst.mkdir(parents=True,exist_ok=True)
    rng=random.Random(seed)
    labels=rng.sample(range(121,986),12)
    ds={}
    truth={"gain":95,"fast_tau":7,"slow_tau":23,"tail":5}
    params=[(94,7,22,4),(95,6,24,6),(95,8,20,4),(96,7,20,5),(94,8,22,3),(96,6,22,6),(94,7,24,6),(96,8,23,4),(95,7,22,6),(95,7,25,4),(94,6,26,5),(96,8,20,6)]
    rng.shuffle(params)
    for i,p in zip(labels,params):
        ds[f"D{i}"]=dict(zip(truth,p))
    sweeps={}
    for j in range(7):
        tag=f"R{rng.randrange(100,999)}"
        while tag in sweeps: tag=f"R{rng.randrange(100,999)}"
        pulse=[]
        while len(pulse)<293:
            pulse += [rng.randrange(3,66)]*rng.randrange(6,25)
        pulse=pulse[:293]
        model=truth.copy()
        model["gain"]+=rng.choice([-1,0,1])
        model["fast_tau"]+=rng.choice([-1,0,1])
        model["tail"]+=rng.choice([-1,0,1])
        tr=predict(model,pulse)
        off=rng.randrange(-4,5)
        lag=rng.randrange(-2,3)
        obs=[]
        for t in range(12,279,2):
            if rng.randrange(11)==0: continue
            noise=rng.choices([-3,-2,-1,0,1,2,3],weights=[1,2,6,10,6,2,1])[0]
            val=tr[t+lag]+off+noise
            radius=rng.choices([0,1,3,7],weights=[9,4,2,1])[0]
            obs.append([t,val-radius,val+radius,rng.choice([1,1,2,3])])
        sweeps[tag]={"pulse":pulse,"observations":obs,"lag_limit":8,"zero_limit":1400}
    curr={"designs":ds,"sweeps":sweeps}
    old=copy.deepcopy(curr)
    keys=list(sweeps)
    for sid in rng.sample(keys,2):
        for t in old["sweeps"][sid]["observations"]:
            bias=(t[0]//27)%3*3-4
            t[1]=t[1]*116//100+bias
            t[2]=t[2]*116//100+bias
    revised_id=rng.choice(list(ds))
    old["designs"][revised_id]["gain"]+=2
    save(dst/"campaign.json",curr)
    save(dst/"previous.json",old)
    rows=[]
    result={}
    for di,d in ds.items():
        result[di]={}
        for sid,s in sweeps.items():
            result[di][sid]=fit(d,s)
    old_rank=sorted((max(fit(d,s)["score"] for s in old["sweeps"].values()),di) for di,d in old["designs"].items())
    complete={old_rank[0][1], old_rank[1][1], list(ds)[2]}
    for di,d in old["designs"].items():
        for sid,s in old["sweeps"].items():
            if rng.random()<.69 or di in complete:
                row={"design":di,"sweep":sid,"stamp":stamp(d,s),"status":"exact"}
                row.update(fit(d,s))
                rows.append(row)
            elif rng.random()<.25:
                row={"design":di,"sweep":sid,"stamp":stamp(d,s),"status":"interrupted","completed_lags":[-8,-7,-6]}
                tr=predict(d,s["pulse"])
                lag=-7
                row["feasible_score"]=sum(w*max(lo-tr[t+lag],tr[t+lag]-hi,0)**2 for t,lo,hi,w in s["observations"])
                row.update(lag=lag,zero=0)
                rows.append(row)
    rng.shuffle(rows)
    (dst/"archive.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rows))
    save(ROOT/"private"/(name+"-reference.json"),result)
    ranking=sorted((max(cell["score"] for cell in cs.values()),di) for di,cs in result.items())
    return {"unique":ranking[0][0]<ranking[1][0], "old_winner_changed":old_rank[0][1]!=ranking[0][1], "unique_previous":old_rank[0][0]<old_rank[1][0]}
