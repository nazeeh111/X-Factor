"""Validate archived inputs, certificates, totals and analytic comparisons.

This lightweight check does not solve the matrix systems. direct_verify.py
reconstructs the inverse inequalities and dual bounds independently of the
optimizer, using NumPy on the archived Gram matrices.
"""
from ast import literal_eval
from hashlib import sha256
from itertools import product
import json
import math
from statistics import fmean
import struct
from zipfile import ZipFile

from audit import close, need, read, reject, require_digest, unique
from exact_directed import certificate

STEPS=(1,10,50,100,250)
SEEDS=(345,2217,6102)
SQUARE=(30,32,17,3,3)


def raw_array(file,name,shape,kind="<f8"):
    with ZipFile(file) as z:
        entry=z.getinfo(name+".npy")
        size=math.prod(shape)*(8 if kind=="<f8" else 16)
        need(size < entry.file_size <= size+4096, "Wrong array size")
        need(z.namelist().count(name+".npy")==1, "Duplicate array")
        raw=z.read(entry)
    need(raw[:8]==b"\x93NUMPY\x01\x00","Array format")
    end=10+int.from_bytes(raw[8:10],"little")
    need(literal_eval(raw[10:end].decode("ascii"))==
         dict(descr=kind,shape=shape,fortran_order=False) and len(raw)==end+size,"Wrong array")
    return raw[end:]


def synthetic(value):
    need(value["exact"]==certificate() and value["seed"]==19174,"Rational example")
    trials=value["random"]
    need([(r["g"],r["m"],r["sample"]) for r in trials]==
         list(product((2,3,4),(1,2,5,8),range(100))),"Random tests")
    for r in trials:
        low,high=r["lower"],r["upper"]
        e,f=r["exchange"]
        need(0 <= high <= 1 and -1e-9 <= high-low <= 1e-5 and
             e-1e-8 <= high and low <= f+1e-8 and -1e-9 <= f-e <= 1e-5 and
             low<=r["symmetric"]+1e-9 and r["column"]<=high+1e-9 and
             -1e-9<=r["observed"]<=.125+1e-9, "Interval, control or exchange")
        if r["g"]==2:
            need(low-1e-8<=r["exact"]<=high+1e-8,"Two-row control")
    extra=value["structured"]
    need([(r["g"],r["kind"],r["sample"]) for r in extra]==
         list(product((2,3,4,5),("orthogonal","parallel","groups"),range(8))),"Class tests")
    for r in extra:
        need(1-1e-10<=r["response"]<=1.125+1e-9 and
             r["lower"]-1e-8<=r["transport"]<=r["upper"]+1e-8 and
             r["column"]<=r["transport"]+1e-8 and r["upper"]-r["lower"]<=1e-5,
             "Commuting class discrepancy")
        if r["kind"]=="orthogonal":
            need(abs(r["transport"]-r["column"])<=1e-10,"Orthogonal slack")
    return dict(random=len(trials),commuting=len(extra),exact=value["exact"],
                cpu_s=value["cpu_s"],wall_s=value["wall_s"])


def sources(folder):
    """Check each recaptured block against its earlier, separately recorded digest."""
    binary=raw_array(folder/"coefficients.npz","rows",(30,32,17,3,8),"<c16")
    width=32*17*3*8*16
    hashes=[sha256(binary[i:i+width]).hexdigest() for i in range(0,len(binary),width)]
    need(hashes==[p["code"] for run in read(folder/"data.json") for p in run["probes"]],
         "Different coefficient maps")
    return len(hashes)


def summarize(folder,data):
    meta=read(folder/"data.json")
    need([r["run"] for r in meta]==[f"envelopes/channels-{s}" for s in SEEDS],"Probe origins")
    grams=raw_array(folder/"grams.npz","grams",SQUARE,"<c16")
    total=0.
    for measurement in meta:
        saved=data[measurement["run"]]["records"]["channel-envelope"]
        for name in ("dictionary","coefficient"):
            need(saved["summary"][name+"_sha256"]==measurement[name],"Probe trajectory")
        probes=measurement["probes"]
        need([(p["step"],p["group"]) for p in probes]==list(product(STEPS,([0,2,4],[1,3,5]))),
             "Probe grid")
        for p in probes:
            require_digest(p["code"])
            width=544*9*16
            need(sha256(grams[:width]).hexdigest()==p["gram"],"Probe digest")
            grams=grams[width:]
        total+=measurement["cpu_s"]
    result=folder/"results"
    items=[json.loads(line,parse_constant=reject,object_pairs_hook=unique)
           for line in (result/"design.jsonl").read_bytes().splitlines()]
    mass=raw_array(result/"witness.npz","mass",SQUARE)
    mu=raw_array(result/"witness.npz","mu",SQUARE[:3])
    matrix=iter(struct.iter_unpack("<9d",mass))
    prices=iter(struct.iter_unpack("<d",mu))
    checks=read(result/"check.json")
    need(len(items)==len(checks["rows"])==30,"Missing block")
    for i,(item,check) in enumerate(zip(items,checks["rows"])):
        need(item["index"]==check["index"]==i and item["bins"]==544 and
             -1e-9<=check["minimum_gap"]<=check["maximum_gap"]<=1e-5+1e-9 and
             0<=item["max_width"]<=1e-5 and abs(check["maximum_gap"]-item["max_width"])<=1e-8 and
             -1e-9<=check["maximum_error"]<=.125+1e-9 and
             0<=check["mean_bound"]<=item["upper"]+1e-9,"Bounds")
        calc=[]
        inactive=0
        for _ in range(544):
            w=next(matrix)
            price,=next(prices)
            need(math.isfinite(price) and price>=0 and all(0<=x<=1+1e-10 for x in w) and
                 all(abs(sum(w[c::3])-1)<1e-10 for c in range(3)), "Column conservation")
            loss=1-(w[0]+w[4]+w[8])/3
            if price==0:
                need(abs(loss)<1e-10,"Unused optimization")
                inactive+=1
            calc.append(loss)
        need(inactive==item["identity"] and close(fmean(calc),item["upper"]) and
             close(item["upper"]-item["lower"],item["mean_width"]) and
             item["lower"]<=min(item["symmetric"],item["envelope"])+1e-9 and
             0<=item["better_common"]<=544-inactive and 0<=item["better_envelope"]<=544,
             "Reconstructed costs")
        if i%2:
            previous=items[i-1]
            seed=SEEDS[i//10]
            original=data[f"envelopes/channels-{seed}"]["records"]["channel-envelope"]
            step=STEPS[(i%10)//2]
            observed=(item["envelope"]+previous["envelope"])/2
            need(abs(original["group_stats"][step-1]["share"]-observed)<1e-10,
                 "Envelope on identical coefficients")
    def batch(rows,decoded):
        return {**{k:sum(r[k] for r in rows) for k in ("bins","identity","better_common","better_envelope")},
                **{k:fmean(r[k] for r in rows) for k in ("lower","upper","symmetric","envelope")},
                "column":fmean(r["mean_bound"] for r in decoded),
                "column_positive":sum(r["positive"] for r in decoded),
                "max_inverse_gap":max(r["maximum_error"] for r in decoded),
                "max_width":max(r["max_width"] for r in rows),
                "column_cpu_s":sum(r["column_cpu_s"] for r in decoded),
                **{k:{field:sum(r[k][field] for r in rows) for field in ("cpu_s","wall_s")}
                   for k in ("directed_time","common_time","envelope_time")}}
    return dict(tests=synthetic(read(folder/"check_directed.json.gz")),
                total=batch(items,checks["rows"]),retrain_cpu_s=total,verify_cpu_s=checks["cpu_s"],
                seeds={s:batch(items[i:i+10],checks["rows"][i:i+10]) for s,i in zip(SEEDS,(0,10,20))})
