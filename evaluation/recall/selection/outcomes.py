"""Definitions shared by the development and prospective exact-set comparisons."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "transfer"))
import grade


def assess(bank, packets, independent=None):
    questions = bank["questions"]
    key = grade.catalogue(bank)
    all_shared = {r["id"] for r in key[0].values() if r["shared"]}
    if independent is not None:
        grade.ensure(set(independent) == {q["id"] for q in questions}, "Missing independent predictions")
        questions = [dict(q, targets=independent[q["id"]]["targets"]) for q in questions]
    scored = []
    for q, leads in zip(questions, packets, strict=True):
        target = q["targets"]
        grade.ensure(len(set(target)) == len(target) <= 3 and set(target) <= all_shared, "Ineligible key")
        result = grade.assess(q, leads, key)
        # Every requested record plus equal lengths excludes all extras.
        result["exact"] = result["complete"] and len(leads) == len(target)
        result["delivered"] = len(leads)
        scored.append(result)
    return scored


def summarize(questions, rows):
    totals = grade.summary(questions, rows)
    totals.update(exact=sum(row["exact"] for row in rows),
                  clean_positive=sum(row["exact"] for row in rows if row["targets"]),
                  delivered=sum(row["delivered"] for row in rows))
    return totals


def changes(before, after, outcome="exact"):
    wins, losses = [], []
    for old, new in zip(before, after, strict=True):
        grade.ensure((old["id"], old["targets"]) == (new["id"], new["targets"]), "Unpaired comparison")
        if old[outcome] != new[outcome]:
            (wins if new[outcome] else losses).append(new["id"])
    return wins, losses


def prefer(before, after, prior_bytes, revised_bytes):
    return (after["exact"] > before["exact"] and after["complete"] >= before["complete"]
            and after["abstained"] >= before["abstained"] and not after["unsafe"]
            and revised_bytes <= prior_bytes)
