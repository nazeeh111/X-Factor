"""Test the analytic path bound, including equality and failure of its hypothesis."""
import json
from math import comb
from pathlib import Path
import runpy
import time

test = runpy.run_path(str(Path(__file__).resolve().with_name("checks.py")))
audit, ordinary, require = test["audit"], test["ordinary"], test["require"]


def H(t):
    return comb(t+2, 3)


def cost(q, m, b, rho, start_with_i):
    # Include ranks 0 to q-1, then attempt the final k-step.
    total = 0
    for n in range(q+1):
        i = int(start_with_i and n > 0)
        k = n-i
        F, G = (k*b+rho)//m, (k*b)//m
        if n == q:
            require(i+F > q, "path did not stop at q")
            return total
        require(i+F <= q, "path stopped too early")
        total += comb(n+2, 2)*(3*q-4*i-3*F-G)
    raise ValueError("missing stop")


def bound():
    seen = equal = terminal = 0
    for q in range(1, 65):
        Hs = [H(t) for t in range(q+2)]
        for stop in range(1, q+2):
            raw = sum(comb(n+2, 2)*(3*q-4*n) for n in range(stop))
            require(raw == 3*(q+1-stop)*Hs[stop], "rank identity")
        for t in range(1, q+2):
            for s in range(1, t+1):
                margin = 3*Hs[s]+Hs[t]-Hs[q]
                if margin < 0:
                    continue
                seen += 1
                equal += margin == 0
                for stop in range(1, q+1):
                    diff = 3*Hs[min(stop, s)]+Hs[min(stop, t)]-Hs[stop]
                    require(diff >= 0 and (diff == 0) == (margin == 0 and stop == q),
                            (q, s, t, stop, diff))
                    terminal += 1
    return dict(criteria=seen, equalities=equal, terminal_ranks=terminal)


def endpoint(q, s, t):
    require(3*H(s)+H(t) == H(q), "noncritical point")
    M = (q+1)**2+1
    m = t*M
    b, rho = m+M, (t-s)*M
    raw = cost(q, m, b, rho, False)
    delayed = cost(q, m, b, rho, True)
    require(raw == 0 and delayed > 0, "no strict delayed path")
    data = dict(q=q, s=s, t=t, all_k=raw, i_then_k=delayed)
    if 2 < q <= 52:
        gens, c = (m, m+1, m+q+1, b), q*m-rho
        require(audit(gens, c)["equality"] == 0, "critical semigroup")
        data["counts"] = ordinary(gens, c)
    return data


def outside():
    q = 24
    g = m, u, a, b = (9489, 9490, 9516, 10218)
    c = q*m
    counts = (16780, 2628, 4048)
    audit(g, c, expected=counts)
    t = (m+b-m-1)//(b-m)
    require(t == 14 and 4*H(t) < H(q), "inside criterion")
    raw = cost(q, m, b, 0, False)
    require(raw == -360, "missing negative path")
    words = sorted((i*u+j*a+k*b, i, j, k) for i in range(q+1)
                   for j in range(q+1-i) for k in range(q+1-i-j))
    best = {}
    for w, i, j, k in words:
        if w < c+m:
            best.setdefault(w % m, (w, i, j, k))
    axes = [max(x[h] for x in best.values()) for h in (1, 2, 3)]
    require(axes == [14, 24, 23] and best[m-1] == (c+m-1, 11, 0, 13)
            and best[15] == (15*u, 0, 1, 13), "scope example")
    carries = sum((j*a) % m+(k*b) % m >= m for w, i, j, k in best.values())
    require(carries == 55, "wrong carry count")
    return dict(q=q, generators=g, c=c, counts=counts, all_k=raw,
                axis_maxima=axes, carries=carries)


if __name__ == "__main__":
    wall, cpu = time.monotonic(), time.process_time()
    result = bound()
    critical = [endpoint(*data) for data in
                [(2, 1, 1), (14, 5, 13), (30, 18, 20), (52, 31, 36), (199, 120, 138)]]
    print(json.dumps(dict(phase="paths", result=result, critical=critical, outside=outside(),
                          cpu=round(time.process_time()-cpu, 6),
                          elapsed=round(time.monotonic()-wall, 6)), sort_keys=True),
          flush=True)
