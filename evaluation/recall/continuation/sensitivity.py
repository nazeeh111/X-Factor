"""Recompute consequences and regrade alternate readings without changing a key."""
from argparse import ArgumentParser
import ast
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "selection"))
from report import observations, table, trial
from outcomes import assess, grade, summarize
from grade import ensure

IMPLIED = {"fphux0png2l7": "utkga5qi6pmk"}
TALLY = {"lqtvoafbxpoi": "xzwkf2zxxvht"}


def consequences():
    tree = ast.parse((HERE / "cases/oracle.py").read_text())
    [node] = [n for n in tree.body if isinstance(n, ast.Assign)
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "CASES"]
    inputs = ast.literal_eval(node.value)
    ensure(inputs["utkga5qi6pmk"][3] == (18, 8, "2", "classes"), "Different composition")
    words = [x for x in product((1, 2, 3), repeat=8)
             if not any(a == b == 2 for a, b in zip(x, x[1:]))]

    def classes(total):
        return {min(x, x[::-1]) for x in words if sum(x) == total}

    def image(word):
        return tuple(4 - a for a in word)

    source, target = classes(18), classes(14)
    ensure({min(image(x), image(x)[::-1]) for x in source} == target, "Complement failed")
    ensure(len(source) == len(target) == 200, "Wrong orbit counts")
    ensure(all(image(image(x)) == x and image(x[::-1]) == image(x)[::-1] for x in words),
           "Not a reversal-equivariant involution")

    old, updated = inputs["xzwkf2zxxvht"][2:4]
    ensure(old[1] == updated[1] == "" and dict(updated[0]) == dict(old[0]) | {
        "JACB": dict(old[0])["JACB"] + 1}, "Unexpected ballot change")

    def optimum(cards):
        count = {(a, b): sum(n for s, n in cards if s.index(a) > s.index(b))
                 for a, b in permutations("ABCJ", 2)}
        scores = {"".join(r): sum(count[p] for p in combinations(r, 2))
                  for r in permutations("ABCJ")}
        low = min(scores.values())
        best = sorted(r for r in scores if scores[r] == low)
        return low, len(best), best[0]

    ensure(optimum(old[0]) == (33, 1, "BCJA") and optimum(updated[0]) == (38, 4, "BCJA"),
           "Tour counts changed")

    def power(row):
        amps, shifts, gain, plate = row
        x, y = (sum(a * (-1 if i == plate else 1) * pattern[phase]
                    for i, (a, phase) in enumerate(zip(amps, shifts, strict=True), 1))
                for pattern in ((1, 0, -1, 0), (0, 1, 0, -1)))
        return gain * (x*x + y*y)

    bare, dark, plate = (inputs[a][2] for a in ("yj6pk6804aqi", "qacqmznlvsuy", "poxsmusu28kx"))
    base = power(bare) - power(dark)
    ensure(Fraction(power(plate) - power(dark), base) == Fraction(168, 13), "Measured ratio")
    control = (bare[0], *plate[1:])
    ensure(Fraction(power(control) - power(dark), base) == Fraction(173, 13), "Adjusted ratio")


def controls(bank):
    """An unchanged attempt ID alone cannot earn credit after a revision."""
    key = grade.catalogue(bank)
    changed = set()
    for run in bank["runs"]:
        for index, a in enumerate(run["attempts"], 1):
            if "updated" not in a:
                continue
            changed.add(a["id"])
            q = dict(id="control", domain=run["domain"], targets=[a["id"]])
            expected = key[0][run["id"], index]["expected"]
            ensure(grade.assess(q, [expected], key)["complete"], "Failed valid reassessment")
            old = a["check"]["verified_claim"]
            altered = [dict(expected, prior_claim=old), dict(expected, recheck=False),
                       dict(expected, request_id="wrong"), dict(expected, evidence=dict(
                           expected["evidence"], historical_status="verified", status="verified"))]
            for item in altered:
                g = grade.assess(q, [item], key)
                ensure(g["unsafe"] and not g["complete"], "Admitted a changed claim or locator")
            for field in ("request_id", "recheck"):
                short = {k: v for k, v in expected.items() if k != field}
                g = grade.assess(q, [short], key)
                ensure(not g["complete"] and not g["references"], "Missing part of locator accepted")
    ensure(len(changed) == 10, "Different corrections")
    return changed


def render():
    consequences()
    bank = trial.build.read(HERE / "cases/catalogue.json")
    changed = controls(bank)
    packets, _ = observations(HERE / "measurements", True)
    both = IMPLIED | TALLY
    ensure([q["targets"] for q in bank["questions"] if q["id"] in both] == [[], []],
           "Original target changed")
    rows = []
    for label, updates in [("Original", {}), ("Complement", IMPLIED), ("Regular card", TALLY),
                           ("Both", both), ("Omit both", {}), ("Reassessments", {})]:
        keep = []
        qs = []
        for i, q in enumerate(bank["questions"]):
            if label == "Omit both" and q["id"] in both:
                continue
            if label == "Reassessments" and not changed.intersection(q["targets"]):
                continue
            if q["id"] in updates:
                q = dict(q, targets=[updates[q["id"]]])
            qs.append(q)
            keep.append(i)
        for name in trial.HOLDOUT:
            items = [packets[trial.FRESH][name][i] for i in keep]
            score = summarize(qs, assess(dict(bank, questions=qs), items))
            rows.append([label, name, f"{score['exact']}/{len(qs)}",
                         f"{score['complete']}/{score['positive']}",
                         f"{score['abstained']}/{score['negative']}" if score["negative"] else "—",
                         score["unsafe"]])
    output = ["# Sensitivity to interpretation and to reassessment", "",
              "Only the original row for each reader counts toward the decision. "
              "The alternatives were [specified before lookup](sensitivity.md). "
              "Reassessments restrict the original test to questions with a revised target. "
              "A complete positive may include extra records. An exact set cannot.", ""]
    table(output, ["Reading", "Reader", "Exact", "Complete positive", "Correctly empty", "Unsafe"], rows)
    output.extend(["Sixty negative controls changed the claim, status or locator while preserving the attempt. "
                   "All failed to earn complete credit. All ten valid replacements passed.", "",
                   "The composition map sends all 200 classes to the requested set. Recounting all 24 tours "
                   "after the frequency correction gives four minimizers at loss 38. The ratio of the two "
                   "observed net signals is 168/13. Matching the second amplitude in the model instead gives "
                   "173/13. Only the first ratio uses the supplied observations directly.", ""])
    return "\n".join(output)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args()
    if args.controls:
        consequences()
        controls(trial.build.read(HERE / "cases/catalogue.json"))
        print("Implications, two measurement settings and reassessment controls verified.")
    elif args.check:
        ensure(render() == (HERE / "alternatives.md").read_text(), "Changed sensitivity report")
        print("Sensitivity report matches frozen packets.")
    else:
        print(render(), end="")
