"""Register only a five-level example. No novelty, optimality or general theorem credit."""
from contextlib import redirect_stdout
from fractions import Fraction
import json
from pathlib import Path
import re
import runpy
import sys

OBJECTIVE = "Exhibit a reversible five-level chain in the stated original-rate model at h=0.10 and c=0.15 with m > 0.00119 and G > 0.014.\n"
CLAIM = "A five-level chain at h=0.10 and c=0.15 has m > 0.00119 and G > 0.014."


def number(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,4}(?:\.[0-9]{1,30})?", value):
        raise ValueError("Expected a nonnegative decimal string")
    return Fraction(value)


def verify(packet):
    cert = packet["response"].get("certificate")
    if (packet["objective"] != OBJECTIVE or not isinstance(cert, dict)
            or cert.keys() != {"roots", "a", "b", "E", "F"}
            or not isinstance(cert["roots"], list) or len(cert["roots"]) != 5):
        return dict(status="unresolved", detail="Wrong objective or five-level witness format.")
    compute = runpy.run_path(str(Path(__file__).parent/"referee"/"verify.py"))["instance"]
    try:
        roots = list(map(number, cert["roots"]))
        params = tuple(number(cert[key]) for key in ("a", "b", "E", "F"))
        with redirect_stdout(sys.stderr):
            margin, gain = compute(roots, 20, 2, 3, params)
    except (ArithmeticError, ValueError) as error:
        return dict(status="unresolved", detail=f"Invalid chain: {error}")
    if margin <= Fraction(".00119") or gain <= Fraction(".014"):
        return dict(status="unresolved", detail="The chain misses a required margin.")
    return dict(status="verified", verified_claim=CLAIM,
                detail="Exact balance, slow-mode separation, both residuals on ten triples and gain passed.")


if __name__ == "__main__":
    print(json.dumps(verify(json.load(sys.stdin))))
