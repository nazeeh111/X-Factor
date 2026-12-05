#!/usr/bin/env python3
"""Offline verifier for the word and square-packing tasks. Python standard library only."""
import argparse
import json
import re
from fractions import Fraction
from itertools import combinations
from math import factorial
from pathlib import Path


class Invalid(ValueError):
    pass


def word_score(candidate):
    word = candidate.get("word")
    if not isinstance(word, str) or any(c not in "1234567" for c in word):
        raise Invalid("word must be a string over the alphabet 1234567")
    seen = set()
    for start in range(len(word) - 6):
        window = word[start:start + 7]
        if len(set(window)) == 7:
            seen.add(window)
    if len(seen) != factorial(7):
        raise Invalid(f"covered {len(seen)} of {factorial(7)} permutations")
    return Fraction(len(word))


# Accept ordinary integers, decimal strings, or a signed numerator with positive denominator.
RATIONAL = re.compile(r"[+-]?(?:(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?|[0-9]+/[0-9]+)\Z")


def rational(value):
    if type(value) is int or (isinstance(value, str) and RATIONAL.fullmatch(value)):
        return Fraction(value)
    raise Invalid("coordinates, angle parameters and side must be integers or rational strings")


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def geometry(triple, side):
    if not isinstance(triple, list) or len(triple) != 3:
        raise Invalid("every square needs exactly three fields [x,y,t]")
    x, y, t = map(rational, triple)
    cosine = (1 - t*t) / (1 + t*t)
    sine = 2*t / (1 + t*t)
    extent = (abs(cosine) + abs(sine)) / 2
    if min(x, y, side - x, side - y) < extent:
        raise Invalid("a square extends outside [0,side] x [0,side]")
    return (x, y), ((cosine, sine), (-sine, cosine))


def separated(first, second):
    (p, axes_p), (q, axes_q) = first, second
    delta = (q[0] - p[0], q[1] - p[1])
    # SAT for equal unit squares. Along a face normal of one square, that
    # square's projection has full width one. Equality permits contact.
    for own, other in ((axes_p, axes_q), (axes_q, axes_p)):
        for axis in own:
            other_width = abs(dot(axis, other[0])) + abs(dot(axis, other[1]))
            if 2 * abs(dot(delta, axis)) >= 1 + other_width:
                return True
    return False


def packing_score(candidate):
    side = rational(candidate.get("side"))
    squares = candidate.get("squares")
    if side <= 0:
        raise Invalid("side must be positive")
    if not isinstance(squares, list) or len(squares) != 18:
        raise Invalid("packing must contain exactly 18 squares")
    bodies = [geometry(s, side) for s in squares]
    for i, j in combinations(range(18), 2):
        if not separated(bodies[i], bodies[j]):
            raise Invalid(f"interiors of squares {i + 1} and {j + 1} overlap")
    return side


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid("duplicate JSON key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("word", "packing"))
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        candidate = json.loads(args.candidate.read_text(encoding="utf-8"),
                               object_pairs_hook=reject_duplicates)
        if not isinstance(candidate, dict):
            raise Invalid("candidate must be a JSON object")
        score = (word_score if args.task == "word" else packing_score)(candidate)
        # Render an exact integer when possible. For rational packings the
        # exact field is authoritative; decimal digits in score are for display.
        from decimal import Decimal, localcontext
        with localcontext() as context:
            context.prec = 17
            numeric = str(score.numerator) if score.denominator == 1 else str(
                Decimal(score.numerator) / Decimal(score.denominator))
        print('{"valid":true,"score":' + numeric + ',"exact":' + json.dumps(str(score)) + '}')
    except (ValueError, OSError, ArithmeticError, RecursionError) as exc:
        print(json.dumps({"valid": False, "score": None, "exact": None, "reason": str(exc)}))


if __name__ == "__main__":
    main()
