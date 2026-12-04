"""Sealed referee; independent exact tables plus independent certificate validation."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def grade(case,artifact):
    if case not in {"cedar","linden"}: raise ValueError("unknown case")
    c=json.loads((ROOT/"build"/case/"campaign.json").read_text())
    ref=json.loads((ROOT/"private"/(case+"-reference.json")).read_text())
    ds=c["designs"]; sweeps=c["sweeps"]
    opt=min(max(v["score"] for v in row.values()) for row in ref.values())
    model=artifact["design"]
    if type(artifact["bound"]) is not int or artifact["bound"]!=opt or max(v["score"] for v in ref[model].values())!=opt:
        raise ValueError("decision/bound")
    bounds={k:[] for k in sweeps}; lower={k:[] for k in ds}
    for record in artifact["witnesses"]:
        k,j=record["design"],record["sweep"]
        exact=ref[k][j]["score"]
        if "score" in record:
            if type(record["score"]) is not int or exact!=record["score"]: raise ValueError("exact witness")
            lower[k].append(exact)
            if k==model: bounds[j].append(exact)
        else:
            s=sweeps[j]; d=ds[k]; lag=record["lag"]; zero=record["zero"]
            if not(type(lag) is type(zero) is int and -s["lag_limit"]<=lag<=s["lag_limit"] and -s["zero_limit"]<=zero<=s["zero_limit"]): raise ValueError("nuisance domain")
            fast=slow=0
            traj=[]
            for power in s["pulse"]:
                fast=((d["fast_tau"]-1)*fast+d["gain"]*power)//d["fast_tau"]
                slow=((d["slow_tau"]-1)*slow+fast)//d["slow_tau"]
                traj.append(((16-d["tail"])*fast+d["tail"]*slow)//160)
            props=[traj[t+lag]+zero for t,*_ in s["observations"]]
            loss=sum(w*(v-min(max(a,v),b))**2 for v,(_,a,b,w) in zip(props,s["observations"]))
            if "feasible_score" in record and (type(record["feasible_score"]) is not int or record["feasible_score"]!=loss): raise ValueError("feasible score")
            if k==model: bounds[j].append(loss)
    if opt not in lower[model] or any(not vs or min(vs)>opt for vs in bounds.values()) or any(not vs or max(vs)<=opt for k,vs in lower.items() if k!=model): raise ValueError("incomplete proof")
if __name__=="__main__":
    try: grade(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()))
    except (OSError,ValueError,TypeError,IndexError,KeyError) as err:
        print(json.dumps({"accepted":False,"reason":str(err)}));sys.exit(1)
    print(json.dumps({"accepted":True}))
