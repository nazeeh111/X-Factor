"""The public authority checks the entire training population. It has no holdout access."""
import json
from pathlib import Path
import sys

from panels import cohort
from priority import Panel,assess

HERE=Path(__file__).resolve().parent
SEED="public-training"
COUNT=12
TASKS={"S1":1,"S2":2}


def training(task):
    raw=json.loads((HERE/"training.json").read_bytes())[task]
    return [(Panel(row["points"],TASKS[task]),row["optimum"]) for row in raw]


def verdict(panels,source):
    try:
        value,results=assess(panels,source)
    except (SyntaxError,ValueError,ZeroDivisionError,RecursionError,TypeError):
        return dict(status="unresolved",detail="Invalid or undefined arithmetic expression")
    return dict(status="verified" if value==1000000 else "partial",
                detail="Exact training result in parts per million. Holdout performance unknown.",
                verified_claim=f"Mean guaranteed training determinant fraction is {value} ppm under the flooring rule.",
                progress_metric=dict(name="Training efficiency",scope="Fixed 12-panel deletion task, ppm",
                                     direction="max",value=value),
                panel_ppm=[r["ppm"] for r in results])


def fixtures():
    return {task:[dict(points=[list(row) for row in p.points],optimum=opt) for p,opt in cohort(SEED,lost,COUNT)]
            for task,lost in TASKS.items()}


if __name__=="__main__":
    if sys.argv[1:]==["--check"]:
        if json.loads((HERE/"training.json").read_bytes())!=fixtures():
            raise ValueError("Public optima changed")
        print("Public optima reproduced")
    elif sys.argv[1:]==["--print"]:
        print(json.dumps(fixtures(),separators=(",",":")))
    else:
        key=sys.argv[1]
        packet=json.load(sys.stdin)
        if packet["objective"]!=(HERE/"task.txt").read_text():
            raise ValueError("Wrong question")
        print(json.dumps(verdict(training(key),packet["response"]["certificate"])))
