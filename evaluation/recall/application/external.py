"""Recompute the two pinned offline search indexes from only the public data."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "browse")]
import upstream
from supply import query, read, require, write


def document(item):
    status = item["status"]
    if status == "unresolved":
        status = "withdrawn_finding" if item["reassessed"] else "candidate_diagnostic"
    fields = [item.get("claim", item.get("diagnostic")), status]
    if "assumptions" in item:
        fields += [item["detail"], json.dumps(item["assumptions"], ensure_ascii=False, sort_keys=True)]
    if item["reassessed"]:
        fields.append("reassessed")
    text = " ".join(fields)
    require("source-id:" not in text and "\n" not in item["title"] + text, "Unusable header or document")
    return item["title"], text


def measure(method, cls, block):
    order = block["order"]
    require(len(order) == len(set(order)) and set(order) == set(block["records"]), "Invalid order")
    docs = [document(block["records"][ref]) for ref in order]
    with TemporaryDirectory() as temp:
        now = upstream.start()
        lookup = (upstream.somem_index(cls, docs, Path(temp), True) if method == "somem"
                  else upstream.direct_index(cls, docs))
        build = upstream.stop(now)
        ranks, costs = {}, {}
        for name, item in sorted(block["questions"].items()):
            now = upstream.start()
            ids = lookup(query(item))
            costs[name] = upstream.stop(now)
            require(len(ids) == len(set(ids)) <= 24 and all(0 <= i < len(order) for i in ids),
                    "Unknown or repeated document")
            ranks[name] = [order[k] for k in ids]
    return dict(build=build, costs=costs, ranks=ranks)


def extract(rows):
    return [{k: v["ranks"] for k, v in block.items()} for block in rows]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--compare", type=Path)
    for name in upstream.PINS:
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    require(not any(s.startswith(("DCI_", "AUTOMEM_")) for s in os.environ), "Use clean settings")
    with TemporaryDirectory() as temp:
        start = upstream.start()
        code = upstream.upstream(vars(args), Path(temp))
        print("Load pinned source", upstream.stop(start), flush=True)
        outcomes = []
        for index, block in enumerate(read(args.source)):
            result = {}
            methods = ("somem", "automem")
            for name in (methods if not index else reversed(methods)):
                result[name] = measure(name, code[name], block)
                print("Completed", index, name, len(result[name]["ranks"]), flush=True)
            outcomes.append(result)
        write(args.output, outcomes)
        if args.compare:
            require(extract(outcomes) == extract(read(args.compare)), "Different rankings")
            print("Repeated rankings identical")


if __name__ == "__main__":
    main()
