"""Offline checks of paired training, fixed-dictionary test and applied factors."""
from ast import literal_eval
import json
from statistics import fmean

from audit import need


SEEDS=(345,2217,6102,4703,9281)
STEPS=(1,10,50,100,250)
METHODS=("cns","channel-matrix","channel-envelope","channel-directed")
TARGET=METHODS[-1]


def probes(folder,data):
    rows=[json.loads(line) for line in (folder/"fit/probes.jsonl").read_text().splitlines()]
    return inspect(rows,data)


def inspect(rows,data):
    for seed,row in zip(SEEDS,rows,strict=True):
        key=f"fit/color-{seed}"
        logs=data[key]["records"][TARGET]
        need(row["run"]==key and row["method"]==TARGET and row["wall_s"]>0 and row["cpu_s"]>0,
             "Missing replay")
        for digest in ("dictionary_sha256","coefficient_sha256"):
            need(row[digest]==logs["summary"][digest],"Replayed endpoint mismatch")
        expected=[(step,group) for step in STEPS for group in ([0,2,4],[1,3,5])]
        need([(t["step"],t["group"]) for t in row["probes"]]==expected,"Applied factors missing")
        for p in row["probes"]:
            need(p["bins"]==544 and 0<=p["zero"]<=p["identity"]<=544 and
                 -1e-9<=p["min_gap"]<=p["max_gap"]<=.125+1e-9,"Inverse response")
            need(0<=p["augmented_gram_error"]<1e-9 and 0<=p["conjugacy_error"]<1e-9 and
                 0<=p["element_error"]<1e-12 and 0<=p["max_change"]<=1. and
                 0<=p["dual_error"]<1e-7 and 0<=p["max_width"]<=1e-5+1e-9,"Sharing certificate")
            need(0<=p["share"]<=p["common"]+1e-5 and 0<=p["common"]<=2/3+1e-10,"Comparator infeasible")
        for step in STEPS:
            pair=[p for p in row["probes"] if p["step"]==step]
            stats=logs["group_stats"][step-1]
            need(abs(stats["share"]-fmean(p["share"] for p in pair))<1e-10 and
                 abs(stats["same_codes_common"]-fmean(p["common"] for p in pair))<1e-9 and
                 abs(stats["active"]+sum(p["identity"] for p in pair)/1088-1)<1e-10 and
                 abs(stats["max_width"]-max(p["max_width"] for p in pair))<1e-7,
                 "Probe disagrees with training log")
    return rows


def outcomes(folder,data,same_trace):
    table={}
    sequence=iter((folder/"fit/sequence.txt").read_text().splitlines())
    def verify_line(prefix,expected):
        entry=next(sequence)
        need(entry.startswith(prefix) and literal_eval(entry[len(prefix):])==expected,"Transcript changed")
    for i,seed in enumerate(SEEDS):
        experiment=data[f"fit/color-{seed}"]
        records=experiment["records"]
        known=i<3
        first=i%4
        rotation=METHODS[first:]+METHODS[:first]
        expected=[label for method in rotation
                  for label in (("reference_cns","cns") if method=="cns" else (method,))]
        need(set(records)==set(expected),"Registered arms")
        for label in expected:
            prefix=f"color-{seed} {label} "
            need(next(sequence)==prefix+"started","Execution order")
            verify_line(prefix,records[label]["summary"])
            if label=="cns":
                verify_line(prefix+"relative errors ",experiment["comparisons"]["cns"])
        verify_line(f"color-{seed} test ",{k:v["last"] for k,v in experiment["held_out"]["runs"].items()})
        if known:
            for method in METHODS[:-1]:
                name="repair" if method=="channel-envelope" else "envelopes" if seed==6102 else "groups"
                old=data[f"{name}/channels-{seed}"]
                need(old["data"]==experiment["data"],"Training samples changed")
                same_trace(old["records"][method],records[method])
        costs={}
        for method in METHODS:
            end=records[method]["summary"]
            test=experiment["held_out"]["runs"][method]
            costs[method]=dict(last=end["last"],ratio=end["ratio"],span=end["span"],
                    reduced=end["ratio"]<.6,settled=end["span"]<=.005,
                    cpu_s=end["cpu_s"],wall_s=end["wall_s"],test=test["last"],
                    test_lower=test["dual"],test_gap=test["relative_gap"],
                    test_cpu_s=test["cpu_s"],test_wall_s=test["wall_s"])
        a,b=costs[TARGET],costs["cns"]
        stats=records[TARGET]["group_stats"]
        table[seed]=dict(known=known,methods=costs,wall_ratio=a["wall_s"]/b["wall_s"],
                         cpu_ratio=a["cpu_s"]/b["cpu_s"],training_delta=a["last"]-b["last"],
                         test_delta=a["test"]-b["test"],
                         overlap=min(a["test"],b["test"])>=max(a["test_lower"],b["test_lower"]),
                         share=fmean(v["share"] for v in stats),active=fmean(v["active"] for v in stats),
                         common=fmean(v["same_codes_common"] for v in stats),
                         max_width=max(v["max_width"] for v in stats),
                         newton_steps=sum(v["iterations"] for v in stats))
    need(next(sequence,None) is None,"Unused launch")
    return table


def report(folder,data,same_trace):
    table=outcomes(folder,data,same_trace)
    runs=probes(folder,data)
    points=[p for r in runs for p in r["probes"]]
    return dict(by_seed=table,total_bins=sum(p["bins"] for p in points),
                identity=sum(p["identity"] for p in points),
                control_maxima={k:max(p[k] for p in points) for k in
                    ("max_gap","augmented_gram_error","conjugacy_error","max_width",
                     "dual_error","max_change","element_error")},
                probe_cpu_s=sum(r["cpu_s"] for r in runs),probe_wall_s=sum(r["wall_s"] for r in runs))
