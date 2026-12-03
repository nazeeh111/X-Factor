"""Supplement the frozen primary checker with an exact conflict-clique certificate."""
import json
from pathlib import Path
import sys

from development import clique_certificate, problem


def check(packet):
    if packet["objective"] != Path("brief.md").read_text():
        raise ValueError("Wrong objective")
    n, items, order = problem(json.loads(Path("instance.json").read_text()))
    checked = clique_certificate(packet["response"]["certificate"], n, items, order)
    claim = f"The maximum packing weight in the supplied instance is at most {checked['upper_bound']}."
    return {"status": "partial", "verified_claim": claim, "detail": claim}


if __name__ == "__main__":
    try:
        result = check(json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        result = {"status": "unresolved", "detail": str(exc)}
    print(json.dumps(result))
