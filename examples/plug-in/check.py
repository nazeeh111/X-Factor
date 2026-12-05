"""Check an upper bound from a route and a matching lower bound from labels."""
import json
import sys
from itertools import pairwise
from pathlib import Path

OBJECTIVE = (
    "Certify the exact minimum total cost of a route from S to T in the "
    "directed network in network.json, using the supplied integer edge costs.\n"
)


def verify(packet, edges):
    if packet["objective"] != OBJECTIVE:
        raise ValueError("This checker supports only the exact objective in objective.txt.")
    certificate = packet["response"].get("certificate")
    if not isinstance(certificate, dict):
        raise TypeError("Supply an object with cost, route and labels.")
    cost, route, labels = (certificate.get(key) for key in ("cost", "route", "labels"))
    weights = {(source, target): weight for source, target, weight in edges}
    vertices = {vertex for edge in weights for vertex in edge}
    if type(cost) is not int or not isinstance(labels, dict) or set(labels) != vertices:
        raise ValueError("Supply an integer cost and a label for each vertex.")
    if any(type(value) is not int for value in labels.values()):
        raise ValueError("Each label must be an integer.")
    if not isinstance(route, list) or len(route) < 2 or any(type(v) is not str for v in route):
        raise ValueError("Supply a route as a list of vertex names.")
    if route[0] != "S" or route[-1] != "T":
        raise ValueError("Route must start at S and end at T.")
    arcs = list(pairwise(route))
    if any(arc not in weights for arc in arcs) or sum(weights[arc] for arc in arcs) != cost:
        raise ValueError("Route must use only supplied arcs and have the stated cost.")
    if labels["T"] - labels["S"] != cost:
        raise ValueError("Label difference at T and S must equal the route cost.")
    for source, target, weight in edges:
        if labels[target] - labels[source] > weight:
            raise ValueError(f"Labels violate the edge bound for {source} → {target}.")
    route_sum = " + ".join(str(weights[arc]) for arc in arcs) + f" = {cost}" if len(arcs) <= 5 else str(cost)
    return {
        "status": "verified",
        "detail": "The route attains the cost. Summing edge inequalities gives the matching lower bound.",
        "verified_claim": f"The minimum total route cost from S to T is {cost}.",
        "worked_example": (
            f"The submitted route costs {route_sum}, so that cost is attainable. On every edge "
            "the increase in label is at most the edge cost. Sum these inequalities along any S-to-T route. "
            f"The intermediate labels cancel, leaving a lower bound of {labels['T']} − ({labels['S']}) = {cost}. "
            "The submitted route attains this lower bound."
        ),
    }


if __name__ == "__main__":
    edges = json.loads(Path("network.json").read_text())
    try:
        finding = verify(json.load(sys.stdin), edges)
    except (TypeError, ValueError) as error:
        finding = {"status": "unresolved", "detail": str(error)}
    print(json.dumps(finding))
