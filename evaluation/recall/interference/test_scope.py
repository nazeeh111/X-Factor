"""Exercise the control on the actual overlap, both inventories and both orders."""
import argparse
from copy import deepcopy
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument


def check(scope, data, reverse, remove):
    import grade
    import ledger
    from view import require

    sample = ledger.inputs(data, reverse, remove)
    catalogue = scope.catalogue(sample)
    refs, retired = catalogue
    collisions = 0
    q = dict(id="validation", domain="validation", targets=[])

    def unsafe(item):
        return scope.assess(q, [item], catalogue)["unsafe"]

    for project in sample["runs"]:
        for i, entry in enumerate(project["attempts"], 1):
            packet = refs[project["id"], i]["expected"]
            require(unsafe(packet) == (not project["share"]), "Wrong project scope")
            if "updated" in entry:
                old = entry["check"]
                obsolete = old.get("verified_claim", old["detail"])
                if obsolete != packet["prior_claim"]:
                    require(unsafe(dict(packet, prior_claim=obsolete)), "Retired claim survived")
            if project["share"] and grade.words(packet["prior_claim"]) in retired:
                collisions += 1
                require(grade.assess(q, [packet], catalogue)["unsafe"], "Expected global false alarm")
                for field in ("assumptions", "recorded_detail"):
                    bad = deepcopy(packet)
                    del bad["evidence"][field]
                    require(unsafe(bad), "Missing condition passed")
                require(unsafe(dict(packet, objective="different")), "Wrong context")
                require(unsafe(dict(packet, record="absent")), "Wrong location")
    require(collisions == 1, "Changed overlap")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--source", type=Path, default=HERE / "cases")
    opts = p.parse_args()
    folder = opts.work.resolve()
    instrument.verify(folder, 1536)
    sys.path[:0] = [str(folder), str(HERE.parent / "selection"), str(HERE.parent / "browse")]
    import ledger
    import scoped_records
    for reverse in (False, True):
        for remove in (False, True):
            check(scoped_records, ledger.load(opts.source), reverse, remove)
    print("Verified public and private records, stale readings and changed assumptions in both orders.")
