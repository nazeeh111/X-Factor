"""Complete the predeclared rotation after an interrupted timing stream."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
PREFIX = "3e1eae4d794211befff7ce16a3fa4cf0ef38ceb2cfa66f0acde63052c73ac4aa"


def schedule(fields, methods):
    for i in range(3):
        for field in fields[i:]+fields[:i]:
            yield dict(kind="direct", field=field, repeat=i+1)
            for mode in methods[i:]+methods[:i]:
                yield dict(kind="trial", field=field, repeat=i+1, mode=mode)


def resume(bench, old, destination):
    manifest = (HERE/"runtime.sha256").read_bytes()
    if sha256(manifest).hexdigest() != "10516f06fd1b704588fdc0c3e6f879adfa8bf84491153488b779c098151b33ae":
        raise ValueError("Wrong experiment")
    for line in manifest.decode().splitlines():
        key, name = line.split("  ")
        if sha256((bench/name).read_bytes()).hexdigest() != key:
            raise ValueError("Changed "+name)
    base = bench/"evaluation"/"repair"
    sys.path[:0] = [str(base), str(base/"cases"), str(base/"replication")]
    from measure import inputs, FIELDS, MODES, direct_pair
    from experiment import clock, encoded, require, spent, trial
    bank, keys, brief = inputs(base/"cases",base/"replication")
    import compute, independent
    jobs = list(schedule(FIELDS, MODES))
    raw = old.read_bytes()
    require(sha256(raw).hexdigest()==PREFIX and len(raw.splitlines())==21, "Wrong prefix")
    for order,line in zip(jobs,raw.splitlines()):
        actual=json.loads(line)
        require(all(actual[k]==v for k,v in order.items()), "Order changed")
    require(jobs[21]==dict(kind="trial",field="math",repeat=2,mode="all"), "Wrong interrupted cell")

    def measure(order):
        field = order["field"]
        case, key = bank[field], keys[field]
        row = dict(order)
        start = clock()
        try:
            if row["kind"]=="direct":
                result = direct_pair(field,case,key,compute.answer,independent.answer)
            else:
                result = trial(field,case,row["mode"],compute.answer,Path(independent.__file__),brief,key)
            row.update(ok=True,result=result)
        except Exception as exc:
            row.update(ok=False,error=type(exc).__name__,reason=str(exc)[-350:])
        row["cost"] = spent(start)
        print(order, row["ok"], row["cost"], flush=True)
        return row

    destination.mkdir()
    with (destination/"timing.jsonl").open("xb") as log:
        log.write(raw)
        log.write(encoded(dict(jobs[21],ok=False,error="HostRestart",cost=None)))
        log.flush()
        for order in jobs[22:]:
            log.write(encoded(measure(order)))
            log.flush()
    # Reproduce that calculation at the end. Never substitute it in primary counts.
    with (destination/"supplement.jsonl").open("xb") as log:
        log.write(encoded(measure(jobs[21])))


if __name__=="__main__":
    if len(sys.argv)!=4:
        raise SystemExit("Specify frozen runtime, first 21 lines, and new results directory")
    resume(*(Path(p).resolve() for p in sys.argv[1:]))
