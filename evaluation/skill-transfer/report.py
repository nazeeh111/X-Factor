"""Audit the saved operator receipts against the registered comparison and open-problem gate."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LIMITS = HERE.parent/"frontiers"/"limits"
sys.path[:0] = [str(HERE), str(LIMITS)]
from exercise import LIMIT, TRIALS, need
from evidence import bench, windows

SHA = "7718c3a09f15328358f5317b48365792f2f3e6ce03901af81cd38be0e3ead5b4"


def compare():
    raw = (HERE/"runs.jsonl").read_bytes()
    need(sha256(raw).hexdigest() == SHA, "Different operator records")
    records = [json.loads(row) for row in raw.splitlines()]
    observations = list(windows())
    first, close = observations[::2], observations[1::2]
    totals = {}
    for label in ("current", "short"):
        subset = [r for r in close if r["arm"] == label]
        need(len(subset) == 6, "Missing comparison arm")
        totals[label] = [Counter(r["task"] for r in subset if r[reader])
                         for reader in ("first","second")]
        print(label,"closing successes",*totals[label])

    def count(rows, arm, field):
        return sum(r[field] for r in rows if r["arm"] == arm)

    need(all(a>=b for a,b in zip(totals["short"],totals["current"])), "Lost a field success")
    need(count(close,"short","error") <= count(close,"current","error"), "More central errors")
    need(count(first,"short","joint") >= count(first,"current","joint"), "Fewer early successes")

    skills = dict(current="42724bb030764142e3a966f720a6f8c0518f0d040d7c656679f3ef15d50209d2",
                  short=bench.digest(LIMITS/"short.md"))
    for i, ((case,arm), r) in enumerate(zip(TRIALS,records,strict=True),1):
        need((i,arm,skills[arm],"R0"+str(case+1))==(r["slot"],r["arm"],r["skill"],r["name"]),
             "Wrong order, text or task")
        need(r["on_time"] == (0 <= r["seconds"] <= LIMIT), "Clock mismatch")
        need(r["attempts"] == [[2],[3,5],[]][case], "Wrong saved checks")
        need(r["passes"] == all(r.get(k) is True for k in
             ("originals","selective","record","proof","resume","on_time")), "Wrong decision")
    for arm in skills:
        group = [r for r in records if r["arm"]==arm]
        passed = sum(r["passes"] for r in group)
        charge = sum(r["seconds"] if r["passes"] else LIMIT for r in group)
        print(arm,passed,"of",len(group),"charged seconds",round(charge,3))
        if arm=="short":
            need(passed==6,"Short text did not pass every operator trial")
    print("Check the offered-token counts and the explanatory notes separately.")


if __name__ == "__main__":
    compare()
