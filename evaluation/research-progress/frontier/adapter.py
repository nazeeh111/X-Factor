"""Check only the edge construction submitted for the frozen Q8 objective."""
import json
from pathlib import Path
import sys

from verify_q8 import check


def verify(packet):
    if packet["objective"] != Path("TASK.md").read_text():
        raise ValueError("Objective differs from the frozen frontier question")
    witness = packet["response"]["certificate"]["witness"]
    edges = witness.get("edges") if isinstance(witness, dict) else witness
    result = check(edges)
    if not result["valid"]:
        raise ValueError(f"Contains a four-cycle: {result['first_four_cycle']}")
    n = result["edge_count"]
    claim = f"The submitted Q8 subgraph has {n} edges and contains no four-cycle."
    return {"status": "verified" if n >= 683 else "partial", "verified_claim": claim,
            "detail": claim, "metric": {"name": "Q8 edge count", "direction": "maximize", "value": n}}


if __name__ == "__main__":
    try:
        finding = verify(json.load(sys.stdin))
    except (ValueError, TypeError, KeyError) as exc:
        finding = {"status": "unresolved", "detail": str(exc)}
    print(json.dumps(finding))
