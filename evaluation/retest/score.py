"""Check the paired design, count every proposal and report per-block time changes."""
from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
ORDER = ("selective","all","fresh")
EXPECTED = {"selective":(5,2,2),"all":(11,2,2),"fresh":(10,10,0)}
RESULT = "21e242e3ec77073ad6540e88f1fa548325de584c655d029a8c1cdd9c2992e57f"


def summary(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    if not rows or len(rows)%3:
        raise ValueError("Incomplete blocks")
    group = defaultdict(list)
    for position, row in enumerate(rows):
        block = position//3
        arm = ORDER[(block+position%3)%3]
        if (row["mode"] != arm or row["repetition"] != 1+block or row["confirmed"] != 10
                or row["conclusions"] != RESULT or tuple(row[k] for k in ("checks","proposals","withdrawn")) != EXPECTED[arm]):
            raise ValueError(f"Science or counterbalance mismatch in row {1+position}")
        if any(not 0 < row[stage][key] < math.inf for stage in ("initial","correction") for key in ("wall_s","cpu_s")):
            raise ValueError("Missing timing")
        group[arm].append(row)
    result = {}
    for arm, items in group.items():
        r = dict(blocks=len(items), checks=items[0]["checks"], new_submissions=items[0]["proposals"])
        for key in ("wall_s", "cpu_s"):
            values = [row["correction"][key] for row in items]
            r["median_"+key] = round(median(values),4)
            r["median_total_"+key] = round(median(row["initial"][key]+row["correction"][key] for row in items),4)
            if arm != "selective":
                # Positive means selective use of saved work cost less.
                r["minus_selective_"+key] = [round(v-y["correction"][key],4)
                                               for v,y in zip(values,group["selective"],strict=True)]
        result[arm] = r
    return result


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"measurements.jsonl"
    print(json.dumps(summary(source),indent=2))
