"""Generate a CRT specialization without factoring its large twist parameter."""
import json
import sys
from itertools import count
from math import isqrt
from pathlib import Path


def polynomial(t):
    return 3*(t*t-1)*(t*t+2)*(2*t*t+1)


def prime_candidates():
    for candidate in count(7, 2):
        if all(candidate % p for p in range(2, isqrt(candidate) + 1)):
            yield candidate


def crt(residues):
    t, modulus = 0, 1
    for residue, q in residues:
        t += modulus * ((residue-t) * pow(modulus, -1, q) % q)
        modulus *= q
    return t if t > 1 else t+modulus


def construct(requested):
    target = sorted(set(requested) | {2, 3, 5})
    q_a = next(q for q in prime_candidates() if q not in target and pow(q-2, (q-1)//2, q) == 1)
    q_b = next(q for q in prime_candidates() if q not in target and q != q_a)
    a = next(a for a in range(q_a) if (a*a+2) % q_a == 0)
    if (a*a+2) % (q_a*q_a) == 0:
        a += q_a
    residues = [(97, 512), (55, 3**7)]
    residues.extend((1+6*p*p, p**3) for p in target if p >= 5)
    residues.extend(((a, q_a**2), (1+q_b, q_b**2)))
    t = crt(residues)
    k = 3*(t*t+2)*(2*t*t+1)
    d = polynomial(t)
    points = [[k*(t*t+2), k*k], [k*(2*t*t+1), t*k*k]]
    return t, {"d": d, "points": points, "descent_primes": [q_a, q_b]}


if __name__ == "__main__":
    target = json.loads(Path(sys.argv[1]).read_text())
    t, certificate = construct(target)
    print(json.dumps({"parameter": t, "certificate": certificate}, indent=2))
