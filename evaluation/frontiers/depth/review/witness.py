"""A depth family with a mixed carry, a lexicographic tie and the final window point."""
import json
from math import comb
from pathlib import Path
import runpy
import time

test = runpy.run_path(str(Path(__file__).resolve().with_name("checks.py")))
audit, require = test["audit"], test["require"]


def evaluate(q):
    t = q+3
    m = (q-2)*t*t+3
    u, a, b, c = m+1, m+t, m+t*t, q*m
    counts = comb(q+3, 4)-2, comb(q+3, 3)-6, 6*q-8
    info = audit((m, u, a, b), c, expected=counts)
    require(info["last_window_position"] and not info["large"], q)
    words = sorted((i*u+j*a+k*b, i, j, k) for i in range(q+1)
                   for j in range(q+1-i) for k in range(q+1-i-j))
    best = {}
    for w, i, j, k in words:
        if w < c+m:
            best.setdefault(w % m, (w, i, j, k))
    require(best[m-1] == (c+m-1, 2, 0, q-2), "last gap class")
    require(best[q] == (c+q, 0, 1, q-2) and a+(q-2)*b == q*u == c+q, "mixed tie")
    require((a % m) + ((q-2)*b % m) >= m, "no mixed carry")
    axes = [max(x[h] for x in best.values()) for h in (1, 2, 3)]
    require(axes == [q-1, q, q-1], "earlier width shortcut")
    return dict(q=q, m=m, a=a, b=b, c=c, counts=counts, axis_maxima=axes)


if __name__ == "__main__":
    wall, cpu = time.monotonic(), time.process_time()
    cases = [evaluate(q) for q in range(4, 25)]
    print(json.dumps(dict(phase="witness", cases=len(cases), endpoint=cases[-1],
                          cpu=round(time.process_time()-cpu, 6),
                          elapsed=round(time.monotonic()-wall, 6)), sort_keys=True),
          flush=True)
