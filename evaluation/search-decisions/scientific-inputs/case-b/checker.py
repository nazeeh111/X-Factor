import json
import sys

METRIC = "absolute determinant"
DIRECTION = "maximize"
UNIT = "integer"
SCOPE = "constructive lower bound for the order-23 Toeplitz sign maximum"


def determinant(matrix):
    n = len(matrix)
    rows = [row[:] for row in matrix]
    previous, sign = 1, 1
    for k in range(n - 1):
        pivot_row = next((i for i in range(k, n) if rows[i][k]), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            rows[k], rows[pivot_row] = rows[pivot_row], rows[k]
            sign = -sign
        pivot = rows[k][k]
        for i in range(k + 1, n):
            factor = rows[i][k]
            for j in range(k + 1, n):
                value = pivot * rows[i][j] - factor * rows[k][j]
                rows[i][j] = value // previous
            rows[i][k] = 0
        previous = pivot
    return sign * rows[-1][-1]


def calculate(certificate):
    diagonal = certificate.get("diagonals")
    if type(diagonal) is not list or len(diagonal) != 45:
        raise ValueError("expected 45 diagonal signs")
    if any(type(d) is not int or d not in (-1, 1) for d in diagonal):
        raise ValueError("each diagonal sign must be integer -1 or 1")
    return abs(determinant([[diagonal[22 + j - i] for j in range(23)] for i in range(23)]))


def claim(score):
    return f"An order-23 Toeplitz sign matrix has absolute determinant {score}, a lower bound for its class."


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
