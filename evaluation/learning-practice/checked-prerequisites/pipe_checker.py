"""Check integer flows in a pair of parallel pipes that rejoin at an outlet."""

import hashlib
import itertools
import json
import sys
from pathlib import Path


def check(cert):
    inlet_cap, outlet_cap = json.loads(Path("network.json").read_text())
    rows = [(i, a, b, o) for i, a, b, o in itertools.product(range(outlet_cap + 1), repeat=4)
            if i <= inlet_cap and i == a + b and a + b == o]
    if cert["kind"] == "identity":
        assert cert["identity"] == "outlet = inlet" and all(i == o for i, a, b, o in rows)
        return "Conservation gives outlet = inlet.", "Summing the two junction balances cancels both interior flows.", {}
    if cert["kind"] == "rating":
        assert cert["rating"] == outlet_cap
        return "The outlet pipe is rated for 5.", "The engineering specification gives the individual outlet rating.", {}
    premise = json.loads(Path("premise.json").read_text())
    assert cert["kind"] == "optimum" and cert["inlet_capacity"] == inlet_cap
    assert premise["identity"] == "outlet = inlet"
    assert premise["domain"] == hashlib.sha256(Path("network.json").read_bytes()).hexdigest()
    witness = tuple(cert["flow"])
    assert witness in rows and witness[-1] == inlet_cap
    purpose = "The checked identity transfers the inlet capacity of 3 to an upper bound on outlet flow."
    return "The maximum outlet flow is 3.", purpose + " The submitted flow attains 3.", {
        "study_exercise": {"citation": premise, "checked_prerequisite": {"source": premise, "purpose": purpose}}}


if __name__ == "__main__":
    try:
        claim, detail, extra = check(json.load(sys.stdin)["response"]["certificate"])
        verdict = dict(status="verified", verified_claim=claim, detail=detail, **extra)
    except (AssertionError, KeyError, TypeError, ValueError):
        verdict = {"status": "unresolved", "detail": "The certificate does not establish the claimed step."}
    print(json.dumps(verdict))
