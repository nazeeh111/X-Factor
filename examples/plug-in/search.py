"""Untrusted candidate generation. Check the returned labels against the original edges."""
import heapq
import json
import sys
from collections import defaultdict
from pathlib import Path


def _potentials(edges, vertices):
    # Bellman–Ford from a virtual zero-cost source to every vertex. Nonnegative
    # networks finish on the first pass. This certificate covers *all* edges.
    labels = dict.fromkeys(vertices, 0)
    for _ in range(len(vertices)):
        changed = False
        for source, target, cost in edges:
            candidate = labels[source] + cost
            if candidate < labels[target]:
                labels[target] = candidate
                changed = True
        if not changed:
            return labels
    raise ValueError("A negative cycle prevents a label bound on every edge.")


def search(edges):
    if not isinstance(edges, (tuple, list)):
        raise ValueError("Supply a list of directed edges.")
    adjacency = defaultdict(list)
    vertices = {"S", "T"}
    for source, target, weight in edges:
        if not all(isinstance(v, str) and v for v in (source, target)) or type(weight) is not int:
            raise ValueError("Each edge needs two nonempty vertex names and an integer cost.")
        adjacency[source].append((target, weight))
        vertices.update((source, target))

    # Johnson reweighting makes Dijkstra valid even with signed integer costs.
    potential = _potentials(edges, vertices)
    frontier = [(0, "S")]
    best, settled, previous = {"S": 0}, {}, {}
    while frontier:
        cost, source = heapq.heappop(frontier)
        if source in settled:
            continue
        settled[source] = cost
        if source == "T":
            break
        for target, weight in adjacency[source]:
            candidate = cost + weight + potential[source] - potential[target]
            if target not in best or candidate < best[target]:
                best[target] = candidate
                previous[target] = source
                heapq.heappush(frontier, (candidate, target))
    if "T" not in settled:
        raise ValueError("No directed route from S to T.")

    route = ["T"]
    while route[-1] != "S":
        route.append(previous[route[-1]])
    # Cap reduced distances at T, including otherwise unreachable vertices.
    # The cap preserves every edge inequality because reduced costs are nonnegative.
    labels = {
        v: settled.get(v, settled["T"]) + potential[v] - potential["S"]
        for v in sorted(vertices)
    }
    return {"cost": labels["T"], "route": route[::-1], "labels": labels}


if __name__ == "__main__":
    try:
        packet = json.load(sys.stdin)
        if packet["input"] != {}:
            raise ValueError("expected an empty input object")
        edges = json.loads(Path("network.json").read_text())
        print(json.dumps(search(edges)))
    except (KeyError, TypeError, ValueError, OSError) as error:
        sys.exit(f"route_search: {error}")
