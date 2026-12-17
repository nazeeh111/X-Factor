"""Stress the all-depth sufficient condition and both equality alternatives."""
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path
import json
import runpy
import time

test = runpy.run_path(str(Path(__file__).resolve().with_name("checks.py")))
generate, ordinary, require = test["generate"], test["ordinary"], test["require"]


def distinct(delta, n, m):
    residues = set()
    for size in range(n+1):
        for word in combinations_with_replacement(delta, size):
            r = sum(word) % m
            if r in residues:
                return False
            residues.add(r)
    return True


def check(m, q, rho, delta, totals):
    c = q*m-rho
    gens = (m, *(m+x for x in delta))
    require(0 < min(delta) <= max(delta) < m, "outside test range")
    if gens[-1] >= c or generate(gens, c) >> (c-1):
        return
    d = len(delta)
    a, b = min(delta), max(delta)
    s, t = (m-rho+b-1)//b, (m+b-1)//b
    H = lambda r: comb(r+d-1, d)
    margin = d*H(s)+H(t)-H(q)
    if margin < 0:
        return
    L, D, _ = ordinary(gens, c, pair_check=(m <= 30))
    E = (d+1)*L-q*D+rho
    first = rho == 0 and q*b < m and distinct(delta, q, m)
    second = (margin == 0 and rho == H(t)-H(s) and s*a >= m-rho and t*a >= m
              and (q-1)*b+rho < 2*m and distinct(delta, q-1, m))
    require(E >= 0 and (E == 0) == (first or second), (gens, c, E, first, second))
    require(not second or a > 1, "second case with adjacency")
    totals.update(dict(cases=1, adjacent=(a == 1), strict=(E > 0),
                       first=int(first), second=int(second), margin_zero=(margin == 0),
                       past_grading=((q-1)*b+rho >= m)))
    totals[f"d{d}"] += 1
    return L, D, E


if __name__ == "__main__":
    wall, cpu = time.monotonic(), time.process_time()
    totals = Counter()
    for m in range(3, 14):
        for d in range(1, m):
            for delta in combinations(range(1, m), d):
                for q in range(2, 8):
                    for rho in (0, m//3, m-1):
                        check(m, q, rho, delta, totals)
    # Larger values with and without the adjacent primitive. Choose
    # near-regular parameters and powers with distinct offset digits.
    for q in range(3, 13):
        for d in range(2, 5):
            for p in (1, 2):
                delta = tuple(p*(q+1)**i for i in range(d))
                for m in (p*(q+1)**d, (q-1)*delta[-1]-1, (q-2)*delta[-1]+1):
                    if m <= delta[-1]:
                        continue
                    for rho in (0, 1, m//7):
                        check(m, q, rho, delta, totals)
    trial = check(1000, 9, 0, (205, 206), totals)
    require(trial == (135, 45, 0), trial)
    print(json.dumps(dict(phase="general", result=totals,
                          cpu=round(time.process_time()-cpu, 6),
                          elapsed=round(time.monotonic()-wall, 6)), sort_keys=True), flush=True)
