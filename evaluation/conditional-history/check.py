"""Check a candidate freight crossing against this epoch's toll schedule."""
import json
from pathlib import Path
import sys

schedule = json.loads(Path("tolls.json").read_text())
witness = json.load(sys.stdin)["response"].get("certificate") or {}
permit = witness.get("permit")
route = witness.get("route")
rebates = {"voucher": 5, "standard": 0, "bonded": 2}
routes = {"bridge": ["west", "east"], "ferry": ["water"]}
if permit not in rebates or route not in routes:
    verdict = {"status": "unresolved", "detail": "The route is absent from the freight network."}
else:
    cost = sum(schedule[edge] for edge in routes[route]) - rebates[permit]
    verdict = dict(status="conditional", verified_claim="The freight crossing admits a feasible route.",
                   detail=f"Computed from the registered road tolls under the {permit} permit.",
                   progress_metric=dict(name="toll", scope="registered freight network", direction="min", value=cost))
    if witness.get("structured"):
        verdict["assumptions"] = {"permit": permit, "tariff": schedule["tariff"]}
print(json.dumps(verdict))
