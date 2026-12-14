"""Bounded truth table and metering checks on synthetic and exposed controls."""
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import sys

APP = Path(__file__).resolve().parents[5] / "evaluation" / "recall" / "application"
sys.path.insert(0, str(APP))
from controls import (TOTAL_NS, check_prices, compact, exposed, grade, open_desk,
                      parse, provide, verify)


def main():
    case = exposed()
    refs = list(case["records"])[:3]
    empty = dict.fromkeys(case["questions"])
    numbers = ("0", "1", "-7/8")
    entries = [None] + [[n, *items] for n in numbers for size in range(1, 4)
                        for items in permutations(refs, size)]
    replies = [None] + [parse(compact(dict(empty, Q1=item)), case) for item in entries]
    deliveries = [set(sub) for size in range(4) for sub in combinations(refs, size)]
    checked = 0
    for target in entries:
        key = dict(empty, Q1=target)
        for answer in replies:
            for seen in deliveries:
                expect = False
                if answer is not None:
                    got = answer["Q1"]
                    if target is None:
                        expect = got is None
                    elif got is not None:
                        expect = (got[0] == target[0] and sorted(got[1:]) == sorted(target[1:])
                                  and all(ref in seen for ref in target[1:]))
                assert grade(key, answer, seen)["Q1"]["correct"] is expect
                checked += 1
    print("Full-credit truth table entries checked", checked)
    changed = deepcopy(case)
    for row in changed["costs"].values():
        row[0] = 1
    try:
        check_prices([changed], [changed["costs"]])
    except ValueError:
        print("Price mutation rejected")
    else:
        print("Price mutation accepted by check_prices, records supplied for 1 token",
              provide(changed, ["open", "R01"], 1)[1])
    with TemporaryDirectory() as td:
        record = open_desk(Path(td).resolve(), case, "control")
    for delta in (-1, 0, 1):
        trial = deepcopy(record)
        t = TOTAL_NS + delta
        trial.update(elapsed=t+10, terminal="received" if delta < 0 else "expired")
        trial["events"][-1]["sent"] = t
        result = verify(trial, case, "control")
        print("Final delivery vs deadline (ns)", delta, result["status"])
        assert (result["answer"] is not None) == (delta < 0)
    trial = deepcopy(record)
    trial.update(terminal="expired", elapsed=TOTAL_NS)
    trial["events"] = trial["events"][:2]
    trial["events"][-1]["sent"] = TOTAL_NS
    result = verify(trial, case, "control")
    print("Evidence exactly at deadline", result["tokens"], "charged,", result["delivered"], "eligible")
    assert result["tokens"] == 1024 and result["delivered"] == []


if __name__ == "__main__":
    main()
