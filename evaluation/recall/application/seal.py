"""Bind every desk, method assignment and instrument before collecting answers."""
from argparse import ArgumentParser
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from assignment import SEED
from supply import assemble, compact, read, slot, write
from view import digest, load, require

INSTRUMENT = ("ask.py", "assignment.py", "controls.py", "desk.py", "external.py", "guide.txt",
              "implementation.md", "launch.txt", "ledger.py", "observe.py", "score.py",
              "search.py", "seal.py", "supply.py", "tokens.py", "view.py", "reader.md",
              "reader.sha256", "commitment.sha256", "pins.sha256")


# Checked twice with o200k_base before any desk opened. A local copy of the
# tokenizer is optional for replay, while the committed prices are mandatory.
PRICES = "ad6ccb3616101d264b4612b38775a6bbfe20d3bd528a8ad5b9f1b6956e907a5d"


def code():
    pins = {name: digest((HERE / name).read_bytes()) for name in INSTRUMENT}
    for row in (HERE / "pins.sha256").read_text().splitlines():
        expected, name = row.split("  ")
        require(digest((HERE.parent / name).read_bytes()) == expected, "Changed input " + name)
    return pins


def name(index):
    return digest(SEED + f"desk/{index}".encode())[:16]


def cases(prepared, target=None):
    schedule, _, _, prices = prepared
    require(digest((compact(prices)+"\n").encode()) == PRICES, "Incorrect token counts")
    require(len(schedule) == 96, "Missing session")
    if target:
        target.mkdir()
    ids, comparable = {}, {}
    for index, spec in enumerate(schedule):
        key = name(index)
        case = slot(prepared, index)
        same = {k: v for k, v in case.items() if k != "suggestions"}
        pair = spec["session"], spec["block"]
        require(same == comparable.setdefault(pair, same), "Unmatched conditions")
        ids[key] = digest((compact(case)+"\n").encode())
        if target:
            write(target / (key + ".json"), case)
    require(len(ids) == 96 and len(comparable) == 16, "Invalid schedule")
    if target:
        write(target / "slots.json", ids)
    return dict(instrument=code(), slots=ids, order=digest(compact(schedule).encode()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--stage", type=Path)
    p.add_argument("--source", type=Path, default=HERE / "cases")
    p.add_argument("--create", type=Path)
    args = p.parse_args()
    commitment = cases(assemble(load(args.source), args.folder), args.stage)
    if args.create:
        write(args.create, commitment)
    else:
        require(read(HERE / "freeze.json") == commitment, "Instrument or session mismatch")
    print("Verified matched conditions, order and 96 desks.", digest(compact(commitment).encode()))
