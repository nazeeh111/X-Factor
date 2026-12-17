"""Compare the actual adaptive kernels to unmodified consensus at a loose cap."""
from argparse import ArgumentParser
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from audit import read,need,decode,delta,line_check,DEFAULT

CASES=(("pairs/scalar-3209","scalar",2,3209,"minimal"),
       ("pairs/vector-3209","vector",3,3209,"minimal"),
       ("fit/color-345","scalar",3,345,"channel-directed"))
BUDGETS={"reference":None,"tight":.125,"loose":2**20}


def run(dest):
    import numpy as np
    from experiment import one,problem,log_json,environment,initial
    dest.mkdir(parents=True)
    for previous,layout,c,seed,key in CASES:
        target=dest/previous
        target.mkdir(parents=True)
        signals,dictionary,inputs=problem(layout,2,32,8,seed,channels=c,source="mir",
                                         correlation="natural",dtype=np.float64)
        records={}
        content=dict(data=inputs,software=environment(),records=records)
        arrays={"initial":initial(dictionary,signals.shape[:2])}
        for tag,tol in BUDGETS.items():
            official=tag=="reference"
            print(previous,tag,flush=True)
            row,d=one(signals,dictionary,"cns" if official else key,3.,2.2,250,official,
                      inverse_tolerance=tol)
            records[tag]=row
            arrays[tag]=d.copy()
            np.savez_compressed(target/"dictionaries.npz",**arrays)
            log_json(target/"records.json.gz",content)
            print(row["summary"]["last"],row["summary"]["cpu_s"],flush=True)


def verify(folder):
    total=0.
    for previous,layout,c,seed,key in CASES:
        path=folder/previous
        case=read(path/"records.json.gz")
        old=read(DEFAULT/previous/"records.json.gz")
        need(case["data"]==old["data"] and case["software"]["sources"]==old["software"]["sources"],
             "Different inputs or solver")
        records=case["records"]
        need(records.keys()==BUDGETS.keys(),"Missing endpoint")
        vals,filters={},{}
        shape=(8,8,c if layout=="vector" else 1,1,8)
        with ZipFile(path/"dictionaries.npz") as z,ZipFile(DEFAULT/previous/"dictionaries.npz") as ref:
            need(sorted(z.namelist())==sorted(label+".npy" for label in (*BUDGETS,"initial")),
                 "Unexpected array")
            need(decode(z,"initial",shape)==decode(ref,"initial",shape),"Initial dictionary changed")
            for tag,tol in BUDGETS.items():
                baseline="reference_cns" if tag=="reference" else key
                row=records[tag]
                stored=old["records"][baseline]
                spec=stored["spec"].copy()
                if tol is not None:
                    spec["inverse_tolerance"]=tol
                need(row["spec"]==spec,"Wrong estimator or tolerance")
                total+=row["summary"]["cpu_s"]
                d=filters[tag]=decode(z,tag,shape,row["summary"]["dictionary_sha256"])
                vals[tag]=line_check(previous,baseline,row,d,shape,250,2,c,False)
                need(row["summary"]["initial"]==stored["summary"]["initial"],"Different initial objective")
                if tag=="loose":
                    need(all(a["active"]==a["share"]==0 for a in row["group_stats"]),"Nonidentity allocation")
                else:
                    for name in ("norms","trajectory","group_stats"):
                        need(row[name]==stored[name],"Changed trajectory "+tag)
                    for name in ("dictionary_sha256","coefficient_sha256"):
                        need(row["summary"][name]==stored["summary"][name],"Changed arrays")
        need(any(a["share"]>0 for a in records["tight"]["group_stats"]),"Inactive control")
        comparison=delta(vals["loose"],filters["loose"],vals["reference"],filters["reference"])
        need(max(comparison.values())<=1e-3,"Did not recover consensus")
        print(previous,comparison)
    print("Nine additional complete runs, 2250 updates. Training CPU seconds",total)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--generate",type=Path,help="Run the optimizers in a prepared workspace")
    parser.add_argument("--verify",type=Path,help="Check with the reference archive in this checkout")
    args=parser.parse_args()
    if args.generate:
        run(args.generate)
    if args.verify or not args.generate:
        verify(args.verify or DEFAULT/"limits")
