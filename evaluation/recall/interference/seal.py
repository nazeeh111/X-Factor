"""Bind all code, inputs, prices and matched conditions before assigning a desk."""
from argparse import ArgumentParser
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument

TOKENS = 1536
PRICES = "847c8dd23197c62f53f586f08e31acad927f7b1ea2e90429d8cb0309aefa51cd"


def runtime(folder):
    """Use a generated, verified copy of the pinned instrument, including both guides."""
    instrument.verify(folder, TOKENS)
    sys.path.insert(0, str(folder))


def name(index):
    from assignment import SEED
    return instrument.sha(SEED + f"desk/{index}".encode())[:16]


def allowance(prepared, readings):
    from assignment import METHODS
    from view import require
    schedule, _, outside, prices = prepared
    require(len(schedule) == 96 and len(readings) == 2, "Incomplete input")
    costs = []
    for key in readings:
        cost = {}
        for row in schedule:
            block = row["block"]
            refs = {r for q in row["questions"] for r in key[q][1]}
            labels = outside[block]["records"]
            value = sum(prices[block][labels[k]][0] for k in refs)
            pair = f'{block}/{row["session"]}'
            require(cost.setdefault(pair, value) == value, "Different minimum cost across methods")
        require(len(cost) == len(schedule) // len(METHODS), "Incomplete group")
        costs.append(cost)
    ceiling = max(max(group.values()) for group in costs)
    return max(1536, 128 * ((ceiling + 256 + 127) // 128)), costs


def cases(prepared, readings, target=None):
    from assignment import METHODS
    from desk import TOKENS as configured, selection, opening
    from supply import compact, slot, write
    from view import digest, require

    schedule, _, _, prices = prepared
    require(digest((compact(prices)+"\n").encode()) == PRICES, "Changed price list")
    tokens, costs = allowance(prepared, readings)
    require(configured == tokens == TOKENS, "Budget inconsistent with protocol")
    ids, comparable, proposals, arms = {}, {}, {}, {}
    staged = []
    for index, row in enumerate(schedule):
        key = name(index)
        method = row["method"]
        case = slot(prepared, index)
        same = {k: v for k, v in case.items() if k not in ("suggestions", "literal")}
        pair = row["session"], row["block"]
        require(same == comparable.setdefault(pair, same), "Unequal common data or order")
        arms.setdefault(pair, []).append(method)
        if method in ("browse", "only"):
            suggestions = case["suggestions"]
            require(suggestions == proposals.setdefault(pair, suggestions), "Ranking changed in ablation")
        enabled = method != "only"
        require(case["literal"] is enabled and ('  find "' in opening(case)) == enabled
                and (selection(case, ["find", "sample"]) is not None) == enabled,
                "Inconsistent tool access")
        ids[key] = digest((compact(case)+"\n").encode())
        if target:
            staged.append((target / (key + ".json"), case))
    require(len(ids) == 96 and len(arms) == 16 and all(sorted(m) == sorted(METHODS)
            for m in arms.values()), "Incomplete matched design")
    pins = {k: digest(v.encode()) for k, v in instrument.sources(tokens).items()}
    implementation = {f: digest((HERE / f).read_bytes()) for f in ("instrument.py", "seal.py")}
    if target:
        target.mkdir()
        for path, data in staged:
            write(path, data)
        write(target / "slots.json", ids)
    return dict(implementation=implementation, instrument=pins, order=digest(compact(schedule).encode()),
                prices=PRICES, minimum=costs, allowance=tokens, slots=ids)


def inputs(folder, source, reader):
    from score import keys
    from supply import assemble
    from view import load
    data = load(source)
    return assemble(data, folder), keys(data, reader.read_bytes())


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--stage", type=Path)
    p.add_argument("--source", type=Path, default=HERE / "cases")
    p.add_argument("--reader", type=Path, default=HERE / "review/predictions.json")
    p.add_argument("--create", type=Path)
    args = p.parse_args()
    runtime(args.work.resolve())
    from supply import compact, read, write
    from view import digest, require
    prepared, keys = inputs(args.folder, args.source, args.reader)
    commitment = cases(prepared, keys)
    if args.create:
        require(not args.stage, "Verify commitment before staging")
        write(args.create, commitment)
    else:
        require(read(HERE / "freeze.json") == commitment, "Instrument or session mismatch")
        if args.stage:
            require(cases(prepared, keys, args.stage) == commitment, "Staging failed")
    print("Verified 96 desks at", TOKENS, "tokens.", digest(compact(commitment).encode()))
