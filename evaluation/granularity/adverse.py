"""Challenge exact replay on the correction archive. Use the original data as read-only."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import report as r


def rejects(label, action):
    try:
        action()
    except ValueError:
        return
    raise RuntimeError(label + " accepted")


def main():
    bank, keys, order = r.cases()
    rows = r.read(r.HERE/"trials.jsonl")
    verify = lambda x:r.verify(x, order, bank, keys)
    complete = verify(rows)
    negatives = 0
    for j in range(1,len(rows),2):
        for path, value in [(("slot",), 0), (("total","cpu_s"), 0.000001),
                            (("result","digest"), "0"*64), (("result","start","checks"), False),
                            (("result","edit","checks"), 0), (("result","edit","before"), True)]:
            copy = rows[:]
            changed = copy[j] = deepcopy(rows[j])
            for k in path[:-1]:
                changed = changed[k]
            changed[path[-1]] = value
            rejects(str(path),lambda: verify(copy))
            negatives += 1
    rejects("missing job", lambda: verify(rows[:-2]))
    rejects("swapped runs", lambda: verify(rows[2:4]+rows[0:2]+rows[4:]))
    old = rows[1]
    rows[1] = {**old,"error":"Rejected"}
    rejects("ambiguous job",lambda:verify(rows))
    del rows[1]["result"]
    failed = verify(rows)
    assert_failure = next(v for v in failed.values() if "failure" in v)
    if len(complete)!=len(failed) or assert_failure["total"]!=old["total"]:
        raise RuntimeError("Dropped assignment or cost")
    text = StringIO()
    with redirect_stdout(text):
        r.report(failed)
        outages = r.read(r.HERE/"outages.jsonl")
        tests = r.read(r.HERE/"controls.jsonl")
        r.checks(bank,outages,tests)
        tests[0]["rejected"] -= 1
        rejects("wrong negative count", lambda:r.checks(bank,outages,tests))
        tests[0]["rejected"] += 1
        outages[0]["missing"][0][1] += 1
        rejects("wrong visibility", lambda:r.checks(bank,outages,tests))
    if "No replacement decision." not in text.getvalue():
        raise RuntimeError("Incomplete assignment allowed a decision")
    print(len(complete), "assignments,", negatives+5, "mutations rejected, failure charged")


if __name__=="__main__":
    main()
