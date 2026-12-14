"""Validate saved dictionaries, costs and all reported trajectory statistics offline.

Uses the standard library. For a full computational replication run repeat.py
with the pinned solver and photos. This program cannot recover missing pixels
or unpublished coefficient maps from a digest.
"""
from argparse import ArgumentParser
from ast import literal_eval
from functools import lru_cache
from hashlib import sha256
from itertools import product
import gzip
import json
import math
from pathlib import Path
import re
import struct
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
DEFAULT = BASE.parent/"logs"
PANEL = ("pgm","cns","constant","spectrum","permuted","stable","half")
CHANNEL = ("channel-singleton","cns","stable","channel-chord","channel-matrix","channel-pooled")
REPS = ("vector","scalar")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def close(a,b):
    return math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,abs_tol=2e-12,rel_tol=2e-11)


def reject(s):
    raise ValueError("Nonfinite value: "+s)


def unique(items):
    table = dict(items)
    need(len(table)==len(items), "Duplicate field")
    return table


def read(path):
    raw = path.read_bytes()
    if path.suffix==".gz":
        raw = gzip.decompress(raw)
    return json.loads(raw, parse_constant=reject, object_pairs_hook=unique)


@lru_cache(None)
def photos():
    p = read(BASE / "photos.json")
    need(len(p)==9 and len(set(p.values()))==9, "Photo registry")
    for value in p.values():
        require_digest(value)
    return p


def require_digest(key):
    need(isinstance(key,str) and re.fullmatch("[0-9a-f]{64}",key) is not None,"Digest format")


def decode(archive, name, shape, digest=None):
    entry = archive.getinfo(name+".npy")
    size = math.prod(shape)
    need(entry.file_size<=8*size+4096, "Oversized dictionary")
    raw = archive.read(entry)
    need(raw[:8]==b"\x93NUMPY\x01\x00", "Unexpected container")
    end = 10+int.from_bytes(raw[8:10],"little")
    header = literal_eval(raw[10:end].decode("ascii"))
    data = raw[end:]
    need(header==dict(descr="<f8",fortran_order=False,shape=shape) and len(data)==8*size, "Expected C-order float64")
    if digest is not None:
        need(sha256(data).hexdigest()==digest, "Dictionary fingerprint")
    d = struct.unpack("<"+str(size)+"d",data)
    need(all(map(math.isfinite,d)), "Nonfinite dictionary")
    return d


def required(*, repair=True):
    """Registered and post-pilot attempts. Order has no role in selection."""
    for seed in (345,346):
        for n in (100,500):
            yield f"gray-{seed}"+("-500" if n>100 else ""), "gray", seed,4,32,8,n,"mir"
    for layout in REPS:
        for source,n in [("examples",100),("mir",250),("mir",500),("examples",500)]:
            final = f"-{source}-{n}" if n!=100 else ""
            yield "color-"+layout+final, layout,345,4,32,64,n,source
        for n in (100,250):
            suffix,source = ("","examples") if n==100 else ("-mir-250","mir")
            yield "mix-"+layout+suffix, layout,345,2,32,8,n,source
        for n in (3,100,250):
            yield f"size-many-{layout}-{n}", layout,345,40,32,64,n,"mir"
            yield f"size-single-{layout}-{n}", layout,345,1,256,64,n,"mir"
        yield f"size-wide-{layout}-500", layout,345,4,64,64,500,"mir"
        for seed in (3209,8263):
            yield f"pairs/{layout}-{seed}", layout,seed,2,32,8,250,"mir"
        yield f"pairs/exchange-{layout}-3209", layout,3209,2,32,8,250,"mir"
    yield "collapse", "vector",345,2,32,8,100,"examples"
    yield "collapse-mir-250", "vector",345,2,32,8,250,"mir"
    yield "joint-250", "joint",345,4,32,8,250,"mir"
    yield "separate-250", "vector",345,4,32,8,250,"mir"
    yield "channels-345", "scalar",345,2,32,8,250,"mir"
    for seed in (345,2217):
        for label in ("channels","cyclic"):
            yield f"groups/{label}-{seed}", "scalar",seed,2,32,8,250,"mir"
    for stage in (("envelopes","repair") if repair else ("envelopes",)):
        for name in ("channels-345","channels-2217","channels-6102","cyclic-6102"):
            yield stage+"/"+name,"scalar",int(name.split("-")[1]),2,32,8,250,"mir"
    for seed in (345,2217,6102,4703,9281):
        yield f"fit/color-{seed}", "scalar",seed,2,32,8,250,"mir"
    for seed,c,k,r,layout in product((915,1739),(2,3),(3,6),("natural","decorrelate","copy"),REPS):
        yield f"panels/p-{seed}-{c}-{k}-{r}-{layout}",layout,seed,k,16,8,100,"mir"


def arms(run):
    if run.startswith("fit/"):
        return {"cns","channel-matrix","channel-envelope","channel-directed"},{"cns"}
    if run.startswith("pairs/exchange-"):
        return {"minimal"},set()
    if run.startswith("pairs/"):
        return {"cns","stable","minimal"},{"cns"}
    if run.startswith(("envelopes/","repair/")):
        if run.startswith("repair/") or not run.endswith("-6102"):
            return {"channel-envelope"},set()
        methods={"channel-envelope","cns","channel-matrix","channel-chord"}
        return methods,({"cns"} if "/channels-" in run else set())
    if run.startswith("panels/"):
        return set(PANEL),set()
    if run.startswith("groups/cyclic"):
        return {"cns","stable","channel-chord","channel-matrix"},set()
    if run.startswith("groups/channels"):
        return set(CHANNEL),{"channel-singleton"}
    if run.startswith("gray"):
        all_four={"ism","cg","pgm","cns"}
        return all_four,all_four
    if run.startswith(("color","size-")):
        return {"pgm"},{"pgm"}
    if run.startswith("mix"):
        return {"cns","zero","spectrum","constant","capped","half","pooled"},{"cns","zero"}
    if run.startswith("collapse"):
        return {"zero","half"},{"zero","half"}
    if run=="channels-345":
        return {"cns","stable"},{"channel-singleton"}
    if run=="joint-250":
        return {"pgm","capped"},set()
    if run=="separate-250":
        return {"pgm","per-channel"},{"pgm"}
    raise ValueError("Unregistered trial "+run)


def norms(d,count):
    return [math.sqrt(math.fsum(v*v for v in d[i::count])) for i in range(count)]


def input_check(record, args):
    run,layout,seed,k,n,m,it,source=args
    d=record["data"]
    channels = 1 if layout=="gray" else 3
    if run.startswith("panels/"):
        _,_,c,_,corr,_=Path(run).name.split("-")
        channels=int(c)
        need(corr==d["channel_test"], "Different intervention")
    else:
        need(d["channel_test"]=="natural", "Unregistered channel intervention")
    if run.startswith("pairs/") and layout=="scalar":
        channels=2
    if run.startswith("pairs/exchange-"):
        need(record["exchange_axis"]==(2 if layout=="scalar" else 3), "Wrong exchange")
        require_digest(record["exchanged_sha256"])
        need(record["exchanged_sha256"]!=d["signal_sha256"], "Unchanged input")
    else:
        need("exchange_axis" not in record and "exchanged_sha256" not in record, "Unexpected exchange")
    expected=(layout,seed,k,n,m,source,channels,8,5,16)
    need(tuple(d[s] for s in ("layout","seed","k","size","filters","source","channels","support",
                               "tikhonov","pad"))==expected,"Incorrect input settings")
    need(record["run"]==Path(run).name and d["dtype"]=="float64","Wrong recording")
    require_digest(d["signal_sha256"])
    require_digest(d["draw"]["sha256"])
    need(d["draw"]["seed"]==seed+10000, "Initial seed")
    need(len(d["images"])==k and len(set(p["crop_sha256"] for p in d["images"]))==k,"Repeated training crop")
    for item in d["images"]:
        for field in ("sha256","crop_sha256"):
            require_digest(item[field])
        need(photos().get(item["photo"])==item["sha256"] and item["sha256"]!=photos()["barbara.png"]
             and item["photo"].endswith(".jpg" if source=="mir" else ".png")
             and item["x"]>=0 and item["y"]>=0, "Unregistered photo or test leakage")
    if "base" in record:
        require_digest(record["reordered_sha256"])
        need(record["order"]==[1,2,0] and run.startswith(("groups/cyclic-","envelopes/cyclic-","repair/cyclic-")),"Unregistered permutation")
    need(("base" in record)==("/cyclic-" in run), "Missing cyclic ordering")
    return (8,8,channels if layout=="vector" else 1,1,m)


def line_check(run,label,row,d,shape,it,k,channels,joint):
    spec=row["spec"]
    metrics=row["summary"]
    official=label.startswith("reference_")
    target=label.removeprefix("reference_")
    expected={"zero":"cns","half":"ism","channel-singleton":"cns"}.get(target,target) if official else target
    need(spec["engine"]==("SPORCO" if official else "template") and spec["method"]==expected,"Wrong engine")
    need(spec["iterations"]==it and spec["lambda_l1"]==.1 and spec["relaxation"]==1
         and spec["mu"]==(.01 if joint else 0.) and spec["zero_mean"] is False
         and spec["backtracking"] is False and spec["adaptive_penalty"] is False,"Protocol change")
    length = 14*k*channels if target in ("pgm","per-channel") else .5*k+7 if target in ("ism","cg") else 2.2
    rho=2.2 if target in ("pgm","per-channel","ism","cg") else 3.
    if run.startswith("collapse"):
        length = 2 if official and target=="half" else 1
    if target=="pooled":
        length = 4.4
    need(close(length,spec["parameter"]) and close(rho,spec["rho"]),"Penalty or inverse step")
    if target=="cg":
        need(spec["layout"]["tolerance"]==.001 and spec["layout"]["max_cg"]==1000, "CG settings")
    require_digest(metrics["coefficient_sha256"])
    need(metrics["cpu_s"]>0 and metrics["wall_s"]>0 and metrics["peak_process_rss"]>0,"Missing cost")
    need(len(row["trajectory"])==len(row["norms"])==it,"Truncated trajectory")
    vals=[]
    for total,fit,ref in row["trajectory"]:
        need(0<=fit<=total and 0<total<math.inf,"Data term or objective")
        need((ref is None and not official) or (official and ref is not None and close(ref,total)),
             "Unexpected reference value")
        vals.append(total)
    span=(max(vals[-10:])-min(vals[-10:]))/vals[-1]
    need(metrics["initial"]>0 and close(metrics["last"],vals[-1]) and close(metrics["span"],span)
         and close(metrics["relative_to_first"],vals[-1]/vals[0])
         and close(metrics["ratio"],vals[-1]/metrics["initial"])
         and metrics["upward"]==sum(a<b for a,b in zip(vals,vals[1:])), "Terminal or stability statistic")
    count=shape[-1]*(channels if label=="per-channel" else 1)
    need(all(len(z)==count for z in row["norms"]), "Missing filter norm")
    err=max(abs(v-1) for step in row["norms"] for v in step)
    need(err<1e-10 and close(metrics["max_norm_error"],err), "Infeasible filter")
    need(all(close(a,b) for a,b in zip(norms(d,count),row["norms"][-1])), "Terminal filter")
    stats=row["group_stats"]
    if label in {"stable","capped","spectrum","zero","half","constant","permuted","minimal"} or label.startswith("channel-"):
        need(len(stats)==it and all(0<=v["active"]<=1 and 0<=v["share"]<1 for v in stats), "Missing shares")
        if label.startswith("channel-"):
            need(spec["layout"]["groups"]=="channel" and
                 spec["layout"]["share"]==label.removeprefix("channel-") and
                 all(v["images"]==k and v["share"] <= (1-1/channels)*v["active"]+1e-12
                     for v in stats),"Channel allocation")
        if label=="channel-directed":
            need(all(0<=v["same_codes_common"]<=2/3+1e-12 and
                     v["share"]<=v["same_codes_common"]+1e-5 and
                     -1e-9<=v["max_width"]<=1e-5 and type(v["iterations"]) is int
                     and v["iterations"]>=0 for v in stats), "Directed allocation log")
        if label=="channel-envelope":
            need(all(v["share"]<=v["same_codes_chord"]+1e-12<=2/3+2e-12 for v in stats),
                 "Matched-code comparison")
        if label=="minimal":
            need(spec["layout"]["groups"]=="doubled" and spec["layout"]["share"]=="minimal"
                 and all(v["pairs"]==(2 if channels==2 else 1)
                         and v["share"] <= v["same_codes_symmetric"]+1e-12 <= .5+2e-12
                         and v["share"] <= .5*v["active"]+1e-12 for v in stats), "Two-row statistics")
        if label in ("stable","capped"):
            need(max(v["peak_gap"] for v in stats)<=.125+1e-10,"Inverse discrepancy exceeded")
    return vals


def delta(trial,d,ref,b):
    need(len(trial)==len(ref) and len(d)==len(b),"Unmatched endpoints")
    norm = math.sqrt(math.fsum((x-y)**2 for x,y in zip(d,b))/math.fsum(y*y for y in b))
    return dict(relative_path=max(abs(x/y-1) for x,y in zip(trial,ref)),
                relative_dictionary=norm,relative_last=abs(trial[-1]/ref[-1]-1))


def probe(folder,args):
    run,layout,seed,k,n,m,it,source=args
    target=folder/run
    record=read(target/"records.json.gz")
    shape=input_check(record,args)
    channels=record["data"]["channels"]
    methods,comparison=arms(run)
    labels=methods|{"reference_"+name for name in comparison}
    need(labels==record["records"].keys(),"Missing or duplicate method")
    if run=="channels-345":
        need({e["label"] for e in record["errors"]}==set(CHANNEL)-methods
             and all(e["type"]=="KeyError" for e in record["errors"]),"Lost the aborted log")
        comparison=set()
    else:
        need("errors" not in record,"Unresolved run failure")
    series, arrays = {},{}
    with ZipFile(target/"dictionaries.npz") as archive:
        need(sorted(archive.namelist())==sorted(name+".npy" for name in labels|{"initial"}),"Archive members")
        initial=decode(archive,"initial",shape)
        need(all(close(v,1.) for v in norms(initial,m)),"Initial filter")
        for label,line in record["records"].items():
            d=decode(archive,label,shape,line["summary"]["dictionary_sha256"])
            arrays[label]=d
            series[label]=line_check(run,label,line,d,shape,it,k,channels,layout=="joint")
    need(len({r["summary"]["initial"] for r in record["records"].values()})==1,"Initialization mismatch")
    if "base" in record:
        comparison=methods
        old=target.parent/("channels-"+str(seed))
        need(old.name==record["base"],"Incorrect reference")
        reference=read(old/"records.json.gz")
        need(reference["data"]==record["data"],"Different image sample")
        with ZipFile(old/"dictionaries.npz") as archive:
            need(initial==decode(archive,"initial",shape),"Initial conditions differ")
            for key in comparison:
                arrays["reference_"+key]=decode(archive,key,shape)
                series["reference_"+key]=[v[0] for v in reference["records"][key]["trajectory"]]
    need(record["comparisons"].keys()==comparison,"Missing comparisons")
    for key in comparison:
        reference="reference_"+key
        actual=delta(series[key],arrays[key],series[reference],arrays[reference])
        saved=record["comparisons"][key]
        need(saved.keys()==actual.keys() and all(close(saved[k],v) for k,v in actual.items()),
             "Recomputed deviation mismatch")
    if run.startswith(("panels/","pairs/","fit/")):
        holdout=read(target/"holdout.json.gz")
        need(holdout["dataset"]=="barbara.png" and holdout["runs"].keys()==labels and
             holdout["iterations"]==60 and holdout["lambda_l1"]==.1 and holdout["rho"]==2.2
             and holdout["crops"]==[[37,39],[170,200],[253,358],[420,180]], "Unexpected test set")
        need(holdout["sha256"]==photos()[holdout["dataset"]],"Wrong holdout source")
        require_digest(holdout["input"])
        need(holdout["input"]!=record["data"]["signal_sha256"], "Identical inputs")
        for output in holdout["runs"].values():
            require_digest(output["coefficient_sha256"])
            need(output["cpu_s"]>0 and output["wall_s"]>0, "Missing test cost")
            last=output["last"]
            need(len(output["trajectory"])==60 and close(output["trajectory"][-1],last)
                 and all(0<v<math.inf for v in output["trajectory"]),"Test losses")
            need(close((last-output["dual"])/last,output["relative_gap"])
                 and output["relative_gap"]>=-1e-10,"Test dual gap")
        record["held_out"]=holdout
    return record


def validate(folder,runs,verbose=False):
    data={}
    source_pins={}
    training={}
    tests={}
    initializations={}
    for args in runs:
        key=args[0]
        if verbose:
            print("Verifying",key,flush=True)
        try:
            record=probe(folder,args)
        except (KeyError, ValueError) as err:
            raise ValueError(key+": "+str(err)) from err
        meta=record["data"]
        case=tuple(meta[k] for k in ("seed","source","k","size","channels","channel_test"))
        captured=(meta["images"],meta["signal_sha256"])
        need(training.setdefault(case,captured)==captured, "Training sample changed")
        init=tuple(meta[k] for k in ("seed","filters","support"))+(meta["channels"] if meta["layout"]=="vector" else 1,)
        need(initializations.setdefault(init,meta["draw"])==meta["draw"],"Different starting dictionaries")
        fingerprints=record["software"]["sources"]
        need(len(fingerprints)==10,"Incomplete solver fingerprints")
        for path,sha in fingerprints.items():
            require_digest(sha)
            need(source_pins.setdefault(path,sha)==sha,"Different SPORCO code")
        if "held_out" in record:
            held=record["held_out"]
            need(tests.setdefault(meta["channels"],held["input"])==held["input"],"Holdout changed")
        data[key]=record
    return data


def count(data):
    rows=[r for rec in data.values() for r in rec["records"].values()]
    tests=[r for rec in data.values() if "held_out" in rec for r in rec["held_out"]["runs"].values()]
    return dict(panels=len(data),runs=len(rows),steps=sum(r["spec"]["iterations"] for r in rows),
                holdouts=len(tests), retained_errors=sum(len(r.get("errors",[])) for r in data.values()),
                cpu_s=math.fsum(r["summary"]["cpu_s"] for r in rows)+math.fsum(t["cpu_s"] for t in tests),
                wall_s=math.fsum(r["summary"]["wall_s"] for r in rows)+math.fsum(t["wall_s"] for t in tests))


if __name__ == "__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--folder",type=Path,default=DEFAULT)
    cli.add_argument("--only",action="append",help="One registered name. Repeat to audit a subset.")
    cli.add_argument("--verbose",action="store_true")
    args=cli.parse_args()
    table={r[0]:r for r in required()}
    selected=[table[n] for n in args.only] if args.only else table.values()
    records=validate(args.folder,selected,args.verbose)
    print(json.dumps(count(records),indent=2))
