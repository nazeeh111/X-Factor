"""Bind the study's public witness checker to the exact frozen objective."""
import json
from pathlib import Path
import sys

from verify import assess


def check(packet):
    if packet["objective"] != Path("brief.md").read_text():
        raise ValueError("Objective differs from the frozen brief")
    certificate = packet["response"]["certificate"]
    result = assess(json.loads(Path("instance.json").read_text()), certificate["witness"], certificate.get("bound"))
    lower = result["lower_bound"]
    upper = result.get("upper_bound")
    claim = f"Feasible objective {lower}."
    if upper is not None:
        claim += f" Certified upper bound {upper}."
    return {"status": "verified" if result.get("optimality_certified") else "partial",
            "detail": claim, "verified_claim": claim,
            "metric": {"name": "feasible objective", "direction": "maximize", "value": lower}}


if __name__ == "__main__":
    try:
        answer = check(json.load(sys.stdin))
    except (KeyError, TypeError, ValueError, AssertionError) as exc:
        answer = {"status": "unresolved", "detail": str(exc)}
    print(json.dumps(answer))
