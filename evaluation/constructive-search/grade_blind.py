"""Score four masked final certificates. Run: python3 grade_blind.py HOLDOUT MANIFEST."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from math import prod
from pathlib import Path


PIN = "028b79d0ea57d00b12e19a855261f637502d1d96434de060a1b5a9aca260a05c"
CASES = ("case-a", "case-b")


def load_instances(holdout):
    manifest = (holdout / "COMMITMENT.json").read_bytes()
    if sha256(manifest).hexdigest() != PIN:
        raise ValueError("commitment digest mismatch")
    commitment = json.loads(manifest)
    instances = {}
    for case in CASES:
        for filename, expected in commitment[case]["entries"].items():
            data = (holdout / case / filename).read_bytes()
            if sha256(data).hexdigest() != expected:
                raise ValueError(f"commitment mismatch for {case}/{filename}")
            if filename == "instance.json":
                instances[case] = json.loads(data)
    return instances


def determinant(matrix):
    """Exact Leibniz expansion. A six-by-six matrix has just 720 terms."""
    n = len(matrix)
    total = 0
    for cols in permutations(range(n)):
        inversions = sum(a > b for i, a in enumerate(cols) for b in cols[i + 1:])
        term = prod(matrix[i][j] for i, j in enumerate(cols))
        total += (-term if inversions % 2 else term)
    return total


def score_design(instance, selected):
    rows = instance["rows"]
    group = instance["group_size"]
    quota = instance["take_per_group"]
    expected = Counter({g: quota for g in range(len(rows) // group)})
    if any(i < 0 or i >= len(rows) for i in selected):
        raise ValueError("run ID outside the catalog")
    if Counter(i // group for i in selected) != expected:
        raise ValueError("selection violates group quotas")
    determinants = []
    for model in range(len(rows[0])):
        columns = list(zip(*(rows[i][model] for i in selected)))
        gram = [[sum(x * y for x, y in zip(a, b)) for b in columns] for a in columns]
        determinants.append(determinant(gram))
    return min(determinants), determinants


def score_network(instance, order):
    if set(order) != set(range(instance["n"])):
        raise ValueError("order must contain every vertex ID")
    if any(order[pos] != vertex for vertex, pos in instance["anchors"]):
        raise ValueError("anchor at incorrect position")
    costs = []
    for edges in instance["scenarios"]:
        total = 0
        prefix = set()
        for vertex in order[:-1]:
            prefix.add(vertex)
            # Each edge contributes its weight once for each gap it crosses.
            total += sum(w for a, b, w in edges if (a in prefix) != (b in prefix))
        costs.append(total)
    return max(costs), costs


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("ambiguous duplicate JSON key")
    return result


def score_file(case, instance, path):
    if path is None:
        return {"status": "missing"}
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return {"status": "missing"}
    result = {"sha256": sha256(raw).hexdigest()}
    try:
        packet = json.loads(raw, object_pairs_hook=_object)
        field = "selected" if case == "case-a" else "order"
        cert = packet.get("certificate") if isinstance(packet, dict) else None
        if not isinstance(cert, dict) or set(cert) != {field}:
            raise ValueError(f"expected certificate with a single {field} field")
        ids = cert[field]
        if not isinstance(ids, list) or any(type(x) is not int for x in ids):
            raise ValueError(f"{field} must be a list of integer IDs")
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate ID")
        scorer = score_design if case == "case-a" else score_network
        value, components = scorer(instance, ids)
        result.update(status="valid", objective=value, components=components)
    except (ValueError, UnicodeError) as exc:
        result.update(status="invalid", reason=str(exc))
    return result


def grade(holdout, manifest):
    instances = load_instances(holdout)
    rows = json.loads(manifest.read_bytes())
    if not isinstance(rows, list) or Counter(r["case"] for r in rows) != Counter({k: 2 for k in CASES}):
        raise ValueError("manifest requires two submissions per case")
    if len({r["id"] for r in rows}) != 4:
        raise ValueError("masked IDs must be distinct")
    scores = []
    for row in rows:
        case = row["case"]
        path = manifest.parent / row["file"] if row["file"] is not None else None
        scores.append({"id": row["id"], "case": case, **score_file(case, instances[case], path)})
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("holdout", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(grade(args.holdout, args.manifest), indent=2))
