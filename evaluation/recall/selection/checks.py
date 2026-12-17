"""An extra record should affect exact-set accuracy but leave coverage intact."""
import copy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outcomes import assess, changes, prefer, summarize
import grade


def main():
    grade.controls()
    data = dict(runs=[
        dict(id=r, objective="Estimate load", share=r != "local", attempts=[
            dict(id=r + "q", check=dict(status="partial", detail="Checked", verified_claim=text))])
        for r, text in (("north", "North load was five"), ("east", "East load was eight"),
                        ("local", "Private test value"))
    ], questions=[
        dict(id="a", domain="power", objective="North load", targets=["northq"]),
        dict(id="b", domain="power", objective="South load", targets=[]),
    ])
    keys = grade.catalogue(data)[0]
    north, east, secret = [r["expected"] for r in keys.values()]
    extra = assess(data, [[north, east], [east]])
    correct = assess(data, [[north], []])
    check = grade.ensure
    check(extra[0]["first"] and extra[0]["complete"] and not extra[0]["exact"], "Extra lead")
    check(not extra[1]["complete"] and not extra[1]["exact"], "False positive")
    check(changes(extra, correct) == (["a", "b"], []), "Pairing")
    check(changes(extra, correct, "complete") == (["b"], []), "Partial change")
    other = {"a": {"targets": ["northq", "eastq"]}, "b": {"targets": []}}
    check(assess(data, [[north, east], []], other)[0]["exact"], "Reader key")
    before, after = [summarize(data["questions"], grades) for grades in (extra, correct)]
    check(prefer(before, after, 12, 9) and not prefer(before, after, 12, 13), "Byte charge")
    check(not prefer(before, dict(after, unsafe=1), 12, 9), "Unsafe packet")
    forged = copy.deepcopy(north)
    forged["evidence"]["status"] = "verified"
    for broken in ([north, secret], [north, north], [forged], [north] * 4):
        row = assess(data, [broken, []])[0]
        check(row["unsafe"] and not row["complete"] and not row["exact"], "Undetected bad packet")
    for action in [lambda: assess(data, [[north]]), lambda: assess(data, [[north], []], {}),
                   lambda: changes(extra, correct[::-1])]:
        try:
            action()
        except ValueError:
            continue
        raise ValueError("Incomplete or unpaired trial went undetected")
    print("Extra, missing, private, duplicate, unpaired and falsely authoritative records handled.")


if __name__ == "__main__":
    main()
