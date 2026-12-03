"""Deterministic protocol replay. No model is called."""
import json
import sys

request = json.load(sys.stdin)
response = {
    "request_id": request["request_id"],
    "strategy": "Find a route and a matching lower bound by checking vertex labels.",
    "sources": [],
}
if not request["previous"]:
    response.update(
        claim="Candidate search requested.", certificate=None, next_action="Inspect the tool observation.",
        tool_call={"name": "route_search", "input": {}},
    )
else:
    certificate = request["previous"][-1]["check"].get("observation")
    if not isinstance(certificate, dict) or not {"cost", "route", "labels"} <= certificate.keys():
        sys.exit("Replay expected the route_search observation. Check capability setup.")
    response.update(
        claim=f"The minimum route cost from S to T is {certificate['cost']}.",
        certificate=certificate,
        next_action="Check the route and edge inequalities independently.",
    )
print(json.dumps(response))
