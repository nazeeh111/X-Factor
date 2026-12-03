"""Check only the submitted network against the exact sorting objective."""
import json
from pathlib import Path
import sys
import tempfile

from verify import check, read_network


def assess(packet):
    if packet["objective"] != Path("TASK.md").read_text():
        raise ValueError("Objective differs from the frozen sorting question")
    witness = packet["response"]["certificate"]["witness"]
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json") as stream:
        json.dump(witness, stream)
        stream.flush()
        result = check(read_network(Path(stream.name)))
    if not result["sorts"]:
        raise ValueError(f"Fails on {result['failing_inputs']} binary inputs")
    count = len(witness["comparators"])
    claim = f"The supplied 14-wire network sorts all 16384 binary inputs with {count} comparators."
    return {"status": "verified" if count <= 50 else "partial", "detail": claim, "verified_claim": claim}


if __name__ == "__main__":
    try:
        result = assess(json.load(sys.stdin))
    except (KeyError, ValueError, TypeError) as exc:
        result = {"status": "unresolved", "detail": str(exc)}
    print(json.dumps(result))
