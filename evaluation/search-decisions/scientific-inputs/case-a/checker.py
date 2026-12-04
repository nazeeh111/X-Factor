import json
import sys
from fractions import Fraction

METRIC = "normalized peak autoconvolution"
DIRECTION = "minimize"
UNIT = "dimensionless rational"
SCOPE = "37-bin explicit upper bound for C1"


def calculate(certificate):
    heights = certificate.get("heights")
    if type(heights) is not list or len(heights) != 37:
        raise ValueError("expected a list of 37 integer heights")
    if any(type(h) is not int or not 0 <= h <= 10**9 for h in heights) or sum(heights) == 0:
        raise ValueError("heights must be integers in [0, 10^9] of positive sum")
    totals = [0] * 73
    for i, a in enumerate(heights):
        for j, b in enumerate(heights):
            totals[i + j] += a * b
    return Fraction(74 * max(totals), sum(heights)**2)


def claim(score):
    return f"A normalized 37-bin witness has exact peak {score}, proving C1 <= {score}."


def evaluate(doc):
    if not isinstance(doc, dict):
        raise ValueError("expected a certificate object")
    certificate = doc.get("certificate", doc)
    if not isinstance(certificate, dict):
        raise ValueError("expected an object containing the certificate fields")
    score = calculate(certificate)
    return {"valid": True, "score": str(score), "score_numerator": score.numerator,
            "score_denominator": score.denominator, "metric": METRIC, "direction": DIRECTION,
            "unit": UNIT, "scope": SCOPE, "verified_claim": claim(score)}


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: python3 checker.py certificate.json")
        with open(sys.argv[1], encoding="utf-8") as stream:
            result = evaluate(json.load(stream))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result = {"valid": False, "score": None, "detail": str(exc),
                  "metric": METRIC, "direction": DIRECTION, "unit": UNIT, "scope": SCOPE}
    print(json.dumps(result))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
