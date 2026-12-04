from pathlib import Path
import json,time
from oracle import evaluate
root=Path(__file__).resolve().parents[1]
for case in ["cedar","linden"]:
    desk=root/"build"/case
    old=json.loads((desk/"previous.json").read_text())
    rows=[json.loads(line) for line in (desk/"archive.jsonl").read_text().splitlines()]
    for r in rows:
        if r["status"]=="exact":
            t=time.monotonic()
            fit=evaluate(old["designs"][r["design"]],old["sweeps"][r["sweep"]])
            assert all(r[k]==v for k,v in fit.items())
            r["acquisition_wall_seconds"]=round(time.monotonic()-t,6)
    (desk/"archive.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    print(case,flush=True)
