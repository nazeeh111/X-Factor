"""Ensure an apparently cheaper response cannot omit a prerequisite or its later check."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import report


def reject(rows):
    try:
        report.verify(rows)
    except ValueError:
        return
    raise RuntimeError("Altered record accepted")


def main():
    rows=[json.loads(s) for s in (report.HERE/"trials.jsonl").read_bytes().splitlines()]
    full=report.verify(rows)
    reject(rows[:-2])
    reject(rows[:3]+rows[5:7]+rows[3:5]+rows[7:])
    count=2
    # Test representatives of all arms and both kinds of correction.
    for j in range(4,28,2):
        for path,value in (
                (("cost","cpu_s"),.000001),
                (("result","required"),0),
                (("result","requested","digest"),"0"*64),
                (("result","requested","rechecked"),[True]),
                (("result","deferred","checks"),-1),
                (("result","deferred","digest"),"0"*64),
                (("result","deferred","rechecked"),[0])):
            alt=rows[:]
            dst=alt[j]=deepcopy(rows[j])
            for key in path[:-1]:
                dst=dst[key]
            dst[path[-1]]=value
            reject(alt)
            count+=1
    rows[4]["error"]="Interrupted"
    reject(rows)
    del rows[4]["result"]
    failed=report.verify(rows)
    entry,=[r for r in failed.values() if "error" in r]
    if len(failed)!=len(full) or report.totals([entry])[0]["cpu_s"]!=entry["cost"]["cpu_s"]:
        raise RuntimeError("Lost failure cost")
    summary=StringIO()
    with redirect_stdout(summary):
        report.report(failed)
    if "No retention decision" not in summary.getvalue():
        raise RuntimeError("Allowed decision despite failure")
    print(len(full),"trials,",count+1,"alterations rejected. Interrupted trial charged.")


if __name__=="__main__":
    main()
