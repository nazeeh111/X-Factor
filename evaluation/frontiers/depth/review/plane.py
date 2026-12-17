"""Exhaust all open parameter regions through depth four without reading a tree."""
from fractions import Fraction
from itertools import combinations
import json
from math import gcd
from pathlib import Path
import runpy
import time

check = runpy.run_path(str(Path(__file__).resolve().with_name("checks.py")))
ideal_count = check["ideal_count"]
require = check["require"]


def interior(values):
    ordered = sorted(values)
    for a, b in zip(ordered, ordered[1:]):
        # Mediant of positive rationals is in the open interval.
        yield Fraction(a.numerator+b.numerator, a.denominator+b.denominator)


def partition(q):
    directions = [(j, k) for k in range(q+1) for j in range(q+1-k)]
    # A total ordering of all fractional parts can change only on one
    # of these lines. Including the zero direction also fixes all G.
    lines = set()
    for (j, k), (r, s) in combinations(directions, 2):
        u, v = j-r, k-s
        if v < 0 or (v == 0 and u < 0):
            u, v = -u, -v
        values = [u+v, 2*u+2*v, 2*u+3*v, u+3*v]
        for h in range(min(values)+1, max(values)):
            d = gcd(u, v, h)
            lines.add((u//d, v//d, h//d))

    cuts = {Fraction(1), Fraction(2)}
    functions = {(-1, 1, 0), (0, 1, 3)}
    for u, v, h in lines:
        if v:
            functions.add((u, v, h))
        else:
            cuts.add(Fraction(h, u))
    for (u, v, h), (s, t, l) in combinations(functions, 2):
        det = u*t-s*v
        if det:
            a = Fraction(h*t-l*v, det)
            if 1 < a < 2:
                b = Fraction(u*l-s*h, det)
                if a <= b <= 3:
                    cuts.add(a)
    samples = regions = 0
    tables = set()
    for a in interior(cuts):
        levels = {(h-u*a)/v for u, v, h in functions}
        levels = {b for b in levels if a <= b <= 3}
        require(min(levels) == a and max(levels) == 3, "missing trapezoid endpoint")
        for b in interior(levels):
            samples += 1
            m = a.denominator*b.denominator
            x, y = a.numerator*b.denominator, b.numerator*a.denominator
            quot = [(j*x+k*y)//m for j, k in directions]
            rem = [(j*x+k*y) % m for j, k in directions]
            require(len(set(rem)) == len(rem), "fractional tie on test point")
            # Raise R from zero through all thresholds, one at a time.
            tab = [[(q+1, q+1)]*(q+1-k) for k in range(q+1)]
            for (j, k), g in zip(directions, quot):
                if g <= q:
                    tab[k][j] = g, g
            for d in sorted(range(len(rem)), key=rem.__getitem__, reverse=True):
                tables.add(tuple(map(tuple, tab)))
                regions += 1
                j, k = directions[d]
                g = quot[d]
                if g < q:
                    tab[k][j] = g+1, g
                else:
                    # The column is absent, independently of G.
                    tab[k][j] = q+1, q+1
    ideals = zeros = 0
    for tab in tables:
        best, ways, size = ideal_count(q, tab)
        require(best >= 0 and (best == 0) == (tab[q][0][0] == q) and
                (best or ways == 1), (q, tab, best, ways))
        ideals += size
        zeros += ways if best == 0 else 0
    require(zeros == 1, "unexpected number of equality cases")
    return dict(q=q, lines=len(lines), slabs=len(cuts)-1, samples=samples,
                vertical_regions=regions, tables=len(tables), ideals=ideals, zero_ideals=zeros)


if __name__ == "__main__":
    for q in range(1, 5):
        wall, cpu = time.monotonic(), time.process_time()
        result = partition(q)
        print(json.dumps(dict(phase="planar", result=result,
                              cpu=round(time.process_time()-cpu, 6),
                              elapsed=round(time.monotonic()-wall, 6)), sort_keys=True),
              flush=True)
