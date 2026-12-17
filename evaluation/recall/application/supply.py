"""Bind the public inventory, delivered texts and fixed-size assignment blocks."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from assignment import METHODS, SEED, shuffle
from view import aliases, decode, digest, load, require, shared


def compact(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def line(name, item):
    """Charge each reference with its full title and statement, including any assumptions."""
    state = item["status"] + (", reassessed" if item["reassessed"] else "")
    text = f'{name} | {item["title"]}\n{state} | ' + item.get("claim", item.get("diagnostic")) + "\n"
    if "assumptions" in item:
        text += item["detail"] + "\nAssumptions " + compact(item["assumptions"]) + "\n"
    return text


def query(item):
    return " ".join([item["objective"], item.get("note", "")]).strip()


def read(path):
    raw = path.read_bytes()
    return decode(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def write(path, data):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(compact(data) + "\n")


def price(blocks, encoder):
    require(encoder.name == "o200k_base", "Wrong encoding")
    return [{ref: [len(encoder.encode_ordinary(raw)), digest(raw.encode())]
             for ref, item in b["records"].items() for raw in [line(ref, item)]} for b in blocks]


def check_prices(blocks, prices):
    for block, costs in zip(blocks, prices, strict=True):
        require(block["records"].keys() == costs.keys(), "Incomplete prices")
        for k, (count, code) in costs.items():
            require(type(count) is int and count > 0 and code == digest(line(k, block["records"][k]).encode()),
                    "Stale record price")


def material(data, folder):
    questions, records = shared(data)
    questions = list(questions.items())
    public, outside = [], []
    for i, name in enumerate(("first", "second")):
        result = read(folder / (name + ".json.gz"))
        # Opaque labels do not reveal subject, truth, attempt or original position.
        labels = aliases(records, SEED.hex() + str(i), "R")
        qlabels = aliases(dict(questions), SEED.hex() + str(i), "X")
        order = [k for k, _ in questions]
        require(set(result["order"]) == set(records) and len(result["order"]) == len(records),
                "Incomplete ledger")
        if not i:
            first = result["order"]
        else:
            require(result["order"] == sum((first[j:j+5] for j in range(75, -1, -5)), []),
                    "Ledger order was not reversed")
        listed = shuffle(records, "desk-order")
        if i:
            listed.reverse()
        block = dict(records={labels[k]: records[k] for k in listed},
                     questions={qlabels[k]: q for k, q in questions},
                     order=[labels[k] for k in listed])
        public.append(block)
        hints = {}
        for key, requested in result["ranks"].items():
            hints[key] = {qlabels[q]: [labels[k] for k in refs]
                          for q, refs in zip(order, requested, strict=True)}
        outside.append(dict(records=labels, questions=qlabels, hints=hints))
    return public, outside


def plan(data):
    groups = {q["id"]: q["domain"] for q in data["questions"]}
    return decode(subprocess.check_output([sys.executable, "-IBS", HERE / "assignment.py"],
                                         input=compact(groups).encode()))


def assemble(data, folder):
    """Only the observer sees this object. Models get their own public desk."""
    public, outside = material(data, folder)
    require(compact(read(folder / "public.json")) == compact(public), "Altered public packet")
    prices = read(folder / "prices.json")
    check_prices(public, prices)
    external = read(folder / "external.json")
    for i, base in enumerate(outside):
        base["hints"]["direct"] = {key: [] for key in public[i]["questions"]}
        for method in ("somem", "automem"):
            base["hints"][method] = external[i][method]["ranks"]
        require(set(base["hints"]) == set(METHODS), "Unknown method")
        for method, hints in base["hints"].items():
            require(set(hints) == set(public[i]["questions"]), "Unmatched public question")
            for refs in hints.values():
                require(set(refs) <= public[i]["records"].keys() and len(refs) == len(set(refs)),
                        "Private, stale or duplicate reference")
    schedule = plan(data)
    require(compact(schedule) == compact(read(folder / "order.json")), "Changed assignment order")
    return schedule, public, outside, prices


def slot(prepared, index):
    schedule, public, outside, prices = prepared
    row = schedule[index]
    block = row["block"]
    mapping = outside[block]["questions"]
    questions = {f"Q{j}": mapping[q] for j, q in enumerate(row["questions"], 1)}
    common = public[block]
    hints = outside[block]["hints"][row["method"]]
    return dict(questions={k: common["questions"][v] for k, v in questions.items()},
                order=common["order"], records=common["records"], costs=prices[block],
                suggestions={k: hints[v] for k, v in questions.items()})


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--source", type=Path, default=HERE / "cases")
    args = parser.parse_args()
    data = load(args.source)
    public, _ = material(data, args.folder)
    write(args.folder / "public.json", public)
    write(args.folder / "order.json", plan(data))
    print("Two public orders and 96 assignments", digest(compact(public).encode()))
