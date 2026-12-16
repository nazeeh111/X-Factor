"""An exact obstruction to using unrestricted path stopping beyond the sufficient bound."""
from fractions import Fraction
from pathlib import Path
from runpy import run_path
import json
import time

test = run_path(str(Path(__file__).resolve().with_name("checks.py")))
require = test["require"]


def next_points(x, step=1):
    for h in range(3):
        if step == 1 or x[h]:
            y = list(x)
            y[h] += step
            yield tuple(y), h


def check():
    q, m, a, b, rho = 12, 1000, 1120, 1121, 640
    c = q*m-rho
    counts = 542, 147, 1044
    test["audit"]((m, m+1, a, b), c, pair_check=True, expected=counts)
    V = {}
    for n in range(q, -1, -1):
        for i in range(n+1):
            for j in range(n+1-i):
                x = (i, j, n-i-j)
                y = j*a+x[2]*b
                F, G = (y+rho)//m, y//m
                if i+F > q:
                    continue
                total = Fraction(3*q-4*i-3*F-G)
                for z, h in next_points(x):
                    total += Fraction(x[h]+1, n+1)*min(0, V.get(z, 0))
                V[x] = total
    start = (0, 0, 0)
    require(V[start] == Fraction(-8, 11), V[start])
    reached, stack = {start}, [start]
    while stack:
        x = stack.pop()
        for z, _ in next_points(x):
            if V.get(z, 0) < 0 and z not in reached:
                reached.add(z)
                stack.append(z)
    violation = min((x, z) for x in reached for z, _ in next_points(x, -1) if z not in reached)
    return dict(q=q, m=m, a=a, b=b, c=c, counts=counts, normalized_value=str(V[start]),
                reached=violation[0], missing_parent=violation[1])


if __name__ == "__main__":
    wall, cpu = time.monotonic(), time.process_time()
    print(json.dumps(dict(phase="adaptive", result=check(),
                          cpu=round(time.process_time()-cpu, 6),
                          elapsed=round(time.monotonic()-wall, 6)), sort_keys=True), flush=True)
