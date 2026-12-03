"""An untrusted route search capability."""
import heapq
import json
import sys
from pathlib import Path


def search(edges):
    frontier = [(0, ["S"])]
    distances = {}
    route = None
    while frontier:
        cost, path = heapq.heappop(frontier)
        end = path[-1]
        if end in distances:
            continue
        distances[end] = cost
        if end == "T":
            route = path
        for source, target, weight in edges:
            if source == end and target not in distances:
                heapq.heappush(frontier, (cost + weight, [*path, target]))
    return {"cost": distances["T"], "route": route, "labels": distances}


if __name__ == "__main__":
    packet = json.load(sys.stdin)
    if packet["input"] != {}:
        sys.exit("route_search expects an empty input object")
    edges = json.loads(Path("network.json").read_text())
    print(json.dumps(search(edges)))
