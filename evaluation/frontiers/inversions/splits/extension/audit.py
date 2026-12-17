"""Check the nine timing receipts and the grammar and size of the largest tree."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math
import re

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def structure(data):
    """Preorder with two children per split. A period marks a closed leaf."""
    require(data.endswith(b"\n"), "Expected a complete line")
    stack = [(0, 0)]
    nodes = leaves = timed = profiles = depth = maximum = offset = 0
    token = re.compile(rb"\.|[A-O][a-n]|@([0-9]+),([0-9]+),")
    while stack:
        height, clocks = stack.pop()
        part = token.match(data, offset)
        require(part is not None, "Invalid or missing decision")
        nodes += 1
        depth = max(height, depth)
        maximum = max(maximum, clocks)
        if data[offset] == ord("."):
            leaves += 1
        else:
            if data[offset] == ord("@"):
                require(int(part[1]) < 450 and int(part[2]) < 1782, "Invalid cut")
                profiles += (clocks == 0)
                timed += 1
                clocks += 1
            else:
                require(clocks == 0, "Unexpected order in the fixed-profile proof")
            stack.extend([(height+1, clocks)] * 2)
        offset = part.end()
    require(offset == len(data)-1, "Trailing data")
    return nodes, leaves, timed, profiles, depth, maximum


def main():
    records = [json.loads(line) for line in (HERE / "times.jsonl").read_text().splitlines()]
    results = json.loads((HERE / "results.json").read_bytes())
    labels = {row["label"]: row for row in records}
    require(len(labels) == len(records) == 20 and len(results) == 9, "Incomplete experiment")
    for row in records:
        require(row["status"] == 0 and 0 < row["cpu"] <= row["cap"] and row["elapsed"] > 0,
                "Unsuccessful comparison")
    for name in ("try", "ref"):
        require(labels["build-"+name]["command"][-2:] == ["-o", name], "Wrong build")
    print("Budget Policy Nodes Generation CPU Check CPU Total CPU Elapsed")
    for bound, name, limit, policies in [(30, "first", 45, (0, 1, 2, 4)),
                                          (32, "second", 315, (4, 2, 1, 0)),
                                          (36, "next", 5500, (0,))]:
        for policy in policies:
            key = f"B{bound}-{name}-{policy}"
            tree = key + ".tree"
            gen, check = labels["gen-"+key], labels["verify-"+key]
            require(gen["command"] == ["./try", "input.txt", bound, tree, policy]
                    and check["command"] == ["./ref", "input.txt", bound, tree]
                    and gen["cap"] == limit and check["cap"] == math.floor(limit-gen["cpu"]),
                    "Incorrect comparison or limit")
            summary = results[key]
            header, split, _ = summary["generator"]
            details = header.split()
            stat = dict(zip(details[::2], map(int, details[1::2])))
            require(stat["H"] == 1782 and stat["budget"] == bound and stat["cap"] == bound-22
                    and stat["open"] == 0 and stat["nodes"] == 2*stat["closed"]-1
                    and stat["closed"] == sum(map(int, split.split()[4:])) + stat["timing"] + 1,
                    "Wrong generator summary")
            receipt = f'Verified H 1782 budget {bound} nodes {stat["nodes"]} rejections {stat["closed"]}'
            require(summary["checker"][0].startswith(receipt + " redundant 0 calls "), "Disputed summary")
            if policy == 0:
                data = (gzip.decompress((HERE / "36.tree.gz").read_bytes()) if bound == 36
                        else (HERE.parent / f"{bound}.tree").read_bytes())
                require(sha256(data).hexdigest() == summary["sha256"] and len(data) == summary["bytes"],
                        "Default policy produced a different tree")
            print(bound, policy, stat["nodes"], *(round(v, 3) for v in (
                gen["cpu"], check["cpu"], gen["cpu"] + check["cpu"], gen["elapsed"] + check["elapsed"])))
    print("Total including compilation", *(round(sum(r[k] for r in records), 3) for k in ("cpu", "elapsed")))
    counts = structure(data)
    require(counts[:3] == (stat["nodes"], stat["closed"], stat["timing"]) and counts[4] == stat["depth"],
            "Tree does not match generator counts")
    print("Nodes, leaves, time splits, affected profiles, depth, max time splits", counts)
    print("Metadata matches. Use replay.py 36 to prove the leaf contradictions.")


if __name__ == "__main__":
    main()
