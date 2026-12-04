#!/usr/bin/env python3
"""Check every triple against the submitted plain-text covering."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys

V = 85
K = 24
INCUMBENT = 75


def evaluate(raw):
    blocks = []
    for number, line in enumerate(raw.decode("ascii").splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) != K or any(not x.isdecimal() for x in fields):
            raise ValueError(f"line {number}: expected {K} decimal integers")
        block = tuple(sorted(map(int, fields)))
        if block[0] < 1 or block[-1] > V or len(set(block)) != K:
            raise ValueError(f"line {number}: expected {K} distinct points in 1..{V}")
        blocks.append(block)
    if not blocks or len(set(blocks)) != len(blocks):
        raise ValueError("expected nonempty, distinct blocks")
    covered = set()
    for block in blocks:
        covered.update(itertools.combinations(block, 3))
    missing = [
        triple for triple in itertools.combinations(range(1, V + 1), 3)
        if triple not in covered
    ]
    return {
        "blocks": len(blocks),
        "covered_triples": len(covered),
        "missing_triples": len(missing),
        "first_missing": missing[:10],
        "complete": not missing,
        "improves_incumbent": not missing and len(blocks) < INCUMBENT,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def xfactor_response():
    payload = json.load(sys.stdin)
    cert = payload.get("response", {}).get("certificate")
    if not isinstance(cert, dict) or not isinstance(cert.get("cover"), str):
        return {"status": "unresolved", "detail": "Expected certificate key cover with plain-text block contents"}
    try:
        evidence = evaluate(cert["cover"].encode("ascii"))
    except (ValueError, UnicodeError) as exc:
        return {"status": "unresolved", "detail": str(exc)}
    b = evidence["blocks"]
    missing = evidence["missing_triples"]
    detail = json.dumps(evidence, sort_keys=True)
    if evidence["improves_incumbent"]:
        return {"status": "verified", "detail": detail,
                "verified_claim": f"C(85,24,3) <= {b}"}
    if evidence["complete"]:
        return {"status": "partial", "detail": detail,
                "verified_claim": f"C(85,24,3) <= {b} (published incumbent is 75)"}
    return {"status": "partial", "detail": detail,
            "verified_claim": f"This {b}-block family misses {missing} triples"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--xfactor", action="store_true")
    args = parser.parse_args()
    if args.xfactor:
        print(json.dumps(xfactor_response(), sort_keys=True))
        return 0
    if args.file is None:
        parser.error("specify a block file or --xfactor")
    try:
        evidence = evaluate(args.file.read_bytes())
    except (ValueError, OSError, UnicodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(evidence, sort_keys=True))
    return 0 if evidence["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
