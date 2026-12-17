"""Group calculations by input dependencies. No calculations or filesystem access."""
from collections import defaultdict


def layout(nodes, method="inputs"):
    """Each node has an id, the direct input group or None, and preceding parents."""
    if method not in ("one", "each", "inputs"):
        raise ValueError("Unknown layout")
    support, labels, blocks = {}, {}, defaultdict(list)
    for node in nodes:
        name, source, parents = node["id"], node["group"], node["parents"]
        if (not isinstance(name, str) or not name.strip() or name in labels or
                source is not None and (not isinstance(source, str) or not source.strip()) or
                not isinstance(parents, list) or not all(isinstance(p, str) and p in labels for p in parents)
                or len(set(parents)) != len(parents)):
            raise ValueError("Choose unique IDs in dependency order and name direct inputs")
        own = frozenset([source]) if source is not None else frozenset()
        keys = support[name] = own.union(*(support[p] for p in parents))
        label = keys if method == "inputs" else name if method == "each" else "all"
        blocks[label].append(node)
        labels[name] = blocks[label][0]["id"]

    # An edge between two distinct input sets strictly increases their size.
    # Tied blocks keep first-appearance order. Each node stays in its original block order.
    ordered = list(blocks.values())
    if method == "inputs":
        ordered.sort(key=lambda rows:len(support[rows[0]["id"]]))
    result = {}
    for rows in ordered:
        key = rows[0]["id"]
        parents = sorted({labels[p] for row in rows for p in row["parents"]} - {key})
        if not all(p in result for p in parents):
            raise ValueError("Invalid grouping")
        result[key] = dict(members=[row["id"] for row in rows], parents=parents,
                           sources=sorted({row["group"] for row in rows if row["group"] is not None}))
    return result
