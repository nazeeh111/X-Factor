"""Validate the pricing and matching guards without opening any investigator's desk."""
from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import seal


def reject(fn, why):
    try:
        fn()
    except ValueError as e:
        if why in str(e):
            return
        raise
    raise AssertionError("Accepted " + why)


def test(prepared, keys):
    from supply import check_prices
    from view import require
    original = seal.cases(prepared, keys)
    require(original["allowance"] == 1536 and len(original["slots"]) == 96, "Wrong desk count")
    require(all(max(c.values()) == 937 for c in original["minimum"]), "Unexpected minimum")
    changed = deepcopy(prepared)
    first = next(iter(changed[3][0]))
    changed[3][0][first][0] += 1
    # The low-level text check intentionally cannot infer the tokenizer count.
    check_prices(changed[1], changed[3])
    reject(lambda: seal.cases(changed, keys), "Changed price list")
    changed[3][0][first][1] = "x" * 64
    reject(lambda: check_prices(changed[1], changed[3]), "Stale record price")
    changed = deepcopy(prepared)
    altered = deepcopy(changed[2][0]["hints"]["only"])
    q = next(iter(altered))
    altered[q] = [] if altered[q] else [first]
    changed[2][0]["hints"]["only"] = altered
    reject(lambda: seal.cases(changed, keys), "Ranking changed in ablation")
    changed = deepcopy(prepared)
    changed[0][0]["questions"] = changed[0][0]["questions"][::-1]
    reject(lambda: seal.cases(changed, keys), "Unequal common data")
    changed = deepcopy(prepared)
    changed[0].pop()
    reject(lambda: seal.cases(changed, keys), "Incomplete input")
    require(seal.cases(prepared, keys) == original, "Control mutated input")
    print("Price, rendering, recommendation parity, ordering and completeness controls passed.")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--source", type=Path, default=HERE / "cases")
    p.add_argument("--reader", type=Path, default=HERE / "review/predictions.json")
    opts = p.parse_args()
    seal.runtime(opts.work.resolve())
    test(*seal.inputs(opts.folder, opts.source, opts.reader))
