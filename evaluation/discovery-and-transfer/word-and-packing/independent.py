#!/usr/bin/env python3
"""Replay one anonymous witness offline: python3 independent.py {word,packing} FILE."""
import argparse
import hashlib
import itertools
import json
import re
from fractions import Fraction
from pathlib import Path


def check_word(witness):
    text = witness["word"]
    if not isinstance(text, str) or set(text) - set("1234567"):
        raise ValueError("invalid alphabet or word type")
    for permutation in itertools.permutations("1234567"):
        required = "".join(permutation)
        if required not in text:
            raise ValueError(f"missing permutation {required}")
    return len(text)


def read_fraction(value):
    if type(value) is not int and not (
        isinstance(value, str) and re.fullmatch(
            r"[+-]?(?:[0-9]+/[0-9]+|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)",
            value)
    ):
        raise ValueError("expected integer or rational string")
    return Fraction(value)


def vertices(square):
    if not isinstance(square, list) or len(square) != 3:
        raise ValueError("each square needs exactly three fields")
    x, y, t = map(read_fraction, square)
    a, b, d = 1 - t*t, 2*t, 2*(1+t*t)
    return [(x + (a*h-b*k)/d, y + (b*h+a*k)/d)
            for h, k in [(-1,-1), (1,-1), (1,1), (-1,1)]]


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def oriented_area(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def interiors_intersect(subject, clip):
    # Clip the first convex polygon against the four left half-planes of the
    # second polygon. Each boundary vertex and crossing is computed exactly.
    for a, b in edges(clip):
        result = []
        for p, q in edges(subject):
            before, after = oriented_area(a, b, p), oriented_area(a, b, q)
            if (before < 0) != (after < 0):
                s = before / (before-after)
                result.append((p[0]+s*(q[0]-p[0]), p[1]+s*(q[1]-p[1])))
            if after >= 0:
                result.append(q)
        subject = result
        if not subject:
            return False
    return sum(p[0]*q[1] - p[1]*q[0] for p, q in edges(subject)) > 0


def check_packing(witness):
    side = read_fraction(witness["side"])
    squares = witness["squares"]
    if side <= 0 or not isinstance(squares, list) or len(squares) != 18:
        raise ValueError("expected positive side and exactly 18 squares")
    polygons = [vertices(square) for square in squares]
    for polygon in polygons:
        if any(min(point) < 0 or max(point) > side for point in polygon):
            raise ValueError("corner outside the container")
    for i, j in itertools.combinations(range(len(polygons)), 2):
        if interiors_intersect(polygons[i], polygons[j]):
            raise ValueError(f"squares {i+1} and {j+1} have overlapping interiors")
    return side


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("repeated JSON field")
    return result


def replay(task, raw):
    digest = hashlib.sha256(raw).hexdigest()
    try:
        witness = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
        if not isinstance(witness, dict):
            raise ValueError("expected a JSON object")
        score = (check_word if task == "word" else check_packing)(witness)
        return {"valid": True, "exact": str(score), "sha256": digest}
    except (ValueError, ArithmeticError, KeyError, RecursionError) as exc:
        return {"valid": False, "exact": None, "sha256": digest, "reason": str(exc)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("word", "packing"))
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.task, args.file.read_bytes())))
