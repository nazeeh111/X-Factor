"""Second derivations. Takes packet data only, never imports the author or grader."""
from collections import defaultdict
from fractions import Fraction as Q
from heapq import heappush, heappop
from itertools import product
from math import prod
from operator import mul
from pathlib import Path
import json


def source(name):
    lines = Path(__file__).with_name(name+".txt").read_text(encoding="utf8").splitlines()
    return json.loads(lines[lines.index("Data")+1])


def quotient(items):
    """De Bruijn states. Merge equal deterministic future languages."""
    width = max(map(len, items))-1
    states = [format(i, f"0{width}b") for i in range(2**width)]
    states = [s for s in states if all(t not in s for t in items)]
    index = dict(zip(states, range(len(states))))
    trans = [[index.get(s[1:]+c, -1) if s+c not in items else -1 for c in "01"] for s in states]
    cls = [0]*len(states)
    while True:
        numbers = {}
        new = []
        for pair in trans:
            key = tuple(cls[x] if x >= 0 else -1 for x in pair)
            new.append(numbers.setdefault(key, len(numbers)))
        if new == cls:
            break
        cls = new
    edges = [[cls[j] for j in trans[cls.index(t)] if j >= 0] for t in range(max(cls)+1)]
    return states, trans, cls, edges


def traces(edges, length):
    n = len(edges)
    I = [[int(i == j) for i in range(n)] for j in range(n)]
    F = []
    for _ in range(length):
        I = [[a+b for a, b in zip(I[row[0]], I[row[1]])] if len(row) == 2
             else I[row[0]] if row else [0]*n for row in edges]
        F.append(sum(v[i] for i, v in enumerate(I)))
    return F


def hankel(f, n, p):
    # Rectangular system for a monic dependence. Last column is the RHS.
    A = [[x % p for x in f[i:i+n+1]] for i in range(n)]
    det = 1
    for j in range(n):
        r = next((i for i in range(j, n) if A[i][j]), None)
        if r is None:
            return None
        if r != j:
            A[j], A[r] = A[r], A[j]
            det = -det
        scale = A[j][j]
        det = det*scale % p
        A[j] = [v*pow(scale, -1, p) % p for v in A[j]]
        for i in range(n):
            if i != j and A[i][j]:
                A[i] = [(a-A[i][j]*b) % p for a, b in zip(A[i], A[j])]
    return [row[-1] for row in A[::-1]], det


def shortest(f, width, p):
    for k in range(1, width+1):
        sol = hankel(f, k, p)
        if sol is None:
            continue
        c, h = sol
        if all((sum(c[j]*f[i-j-1] for j in range(k))-f[i]) % p == 0
               for i in range(k, k+width)):
            return c, h
    raise AssertionError("missing recurrence")


def direct(items, n):
    def word(i):
        return bin((1 << n)+i)[3:]
    width = max(map(len, items))
    return [w for i in range(1 << n) if
            all(t not in (w := word(i))*(1+width//n+1) for t in items)]


def language():
    d = source("R04")
    N, M = d["N"], d["M"]
    before = set(d["blocks"]) | {s[::-1] for s in d["blocks"]}
    after = before | {d["add"], d["add"][::-1]}
    states, G, cls, edges = quotient(after)
    small = quotient(before)[3]
    F, orig = traces(edges, 200), traces(small, 200)
    for i in range(1, 20):
        b, a = direct(before, i), direct(after, i)
        assert (len(b), len(a)) == (orig[i-1], F[i-1])
        if b != a:
            first = [i, len(b), len(a)]
            lost = min(set(b)-set(a))
            break
    ans = dict(anchor=F[d["anchor"]-1], first=first, lost=lost, old=[])
    for p in (2, 3):
        ans["old"].append(len(shortest(orig, len(small), p)[0]))
        ans["c"+str(p)], ans["h"+str(p)] = shortest(F, len(edges), p)

    # Power the quotient directly. A positive cyclic word has a unique
    # suffix state by reading its repeated labels through a whole window.
    D = len(edges)
    mod = 2*M*N
    powers = [[[row.count(i) for i in range(D)] for row in edges]]
    def multiply(A, B):
        cols = list(zip(*B))
        return [[sum(map(mul, row, col)) % mod for col in cols] for row in A]
    while 1 << len(powers) <= N:
        powers.append(multiply(powers[-1], powers[-1]))

    def act(A, k):
        assert k >= 0
        for i in range(k.bit_length()):
            if (k >> i) & 1:
                A = multiply(A, powers[i])
        return A

    def count(n):
        e = (n & -n).bit_length()-1
        A = act(powers[e], n-(1 << e))
        return sum(row[i] for i, row in enumerate(A)) % mod

    # Project the initial seam vector. Propagate each terminal seam indicator
    # backwards by one whole window before projection onto follower classes.
    w = len(states[0])
    L, R = [], []
    for t in (0, 1):
        left = [0]*D
        right = []
        for s, i in zip(states, cls):
            left[i] += all(x not in s[::-1]+s[t:] for x in after)
            right.append(int(all(x not in s+s[::-1][t:] for x in after)))
        for _ in range(w):
            right = [sum(right[i] for i in pair if i >= 0) for pair in G]
        r = [right[cls.index(i)] for i in range(D)]
        assert all(r[i] == k for i, k in zip(cls, right))
        L.append(left)
        R.append(r)

    def fixed(n, r):
        a, b = (1, 0) if n % 2 else (1-r, 1-r)
        m = n//2 + a
        row = act([L[a]], m-2*w)[0]
        return sum(map(mul, row, R[b])) % (4*M)

    for n in (36, 37, 38):
        assert count(n) == F[n-1] % mod
    # Direct enumeration on shorter independent halves via the uncompressed
    # de Bruijn graph also tests both parities and both axes.
    for n in (18, 19, 20):
        for r in (0, 1):
            a, b = (1, 0) if n % 2 else (1-r, 1-r)
            k = n//2+a
            total = 0
            for i in range(1 << k):
                x = format(i, f"0{k}b")
                y = x+x[::-1][b:k-a]
                assert len(y) == n
                total += all(z not in y+y for z in after)
            v = [int(all(z not in s[::-1]+s[a:] for z in after)) for s in states]
            for _ in range(k-w):
                u = [0]*len(v)
                for i, pair in enumerate(G):
                    for j in pair:
                        if j >= 0:
                            u[j] += v[i]
                v = u
            assert total == sum(value for value, s in zip(v, states)
                                if all(z not in s+s[::-1][b:] for z in after))

    # Each reflection i -> r-i restricts to the same formula on a quotient
    # period. Invert each reflection separately before averaging.
    samples, base, f0, f1 = [], 0, 0, 0
    assert N == 2*3**7*5**5 and N % 2 == 0
    for choices in product([1, 2], [1, 3], [1, 5]):
        n = N//prod(choices)
        sign = (-1)**sum(x != 1 for x in choices)
        v, a, b = count(n), fixed(n, 0), fixed(n, 1)
        samples.append([n, v, a, b])
        base += sign*v
        f0 += sign*a
        f1 += sign*b
        if n == N:
            ans.update(raw=v, axes=[a, b])
    ans["necklaces"], rem = divmod(base % mod, N)
    assert rem == 0
    ans["symmetric"], rem = divmod((f0+f1) % (4*M), 2)
    assert rem == 0
    ans["bracelets"], rem = divmod((ans["necklaces"]+ans["symmetric"]) % (2*M), 2)
    assert rem == 0
    return dict(answer=ans, terms=F, original=orig, samples=sorted(samples))


def solve(rows, rhs):
    n = len(rows)
    A = [list(map(Q, row+[v])) for row, v in zip(rows, rhs)]
    for i in range(n):
        j = next(j for j in range(i, n) if A[j][i])
        A[i], A[j] = A[j], A[i]
        A[i] = [x/A[i][i] for x in A[i]]
        for j in range(n):
            if j != i:
                A[j] = [x-A[j][i]*y for x, y in zip(A[j], A[i])]
    return [row[-1] for row in A]


def sign_certified(c, roots, low, high):
    """Divide known contacts out exactly and minimize the remaining quadratic."""
    def val(x):
        return sum(y*x**i for i, y in enumerate(c))
    for x in roots:
        assert val(x) == 0
        out = [c[-1]]
        for a in c[-2:0:-1]:
            out.insert(0, a+x*out[0])
        c = [-a for a in out] if x == high else out
    assert len(c) <= 3
    tests = [low, high]
    if len(c) == 3 and c[2] > 0:
        t = -c[1]/(2*c[2])
        if low < t < high:
            tests.append(t)
    return min(map(val, tests)) >= 0


def optical():
    d = source("R05")
    old = d["original"]
    a, b = solve([[old[i], old[i+1]] for i in range(2)], [-old[2], -old[3]])
    assert old[4]+a*old[2]+b*old[3] == 0
    r, s = [x for x in range(13) if x*x+b*x+a == 0]
    H = Q(old[1]-r, s-r)
    base = [Q(u, d["divisor"]) for u, _ in d["corrected"]]
    slope = [Q(v, d["divisor"]) for _, v in d["corrected"]]
    m = lambda z: [u+v*z for u, v in zip(base, slope)]
    gap = min(sum(c*y for c, y in zip([a*a, 2*a*b, b*b+2*a, 2*b, 1], m(z)))
              for z in (-1, 1))
    ans = dict(variance=old[2]-old[1]**2, old=H, poly=[int(a), int(b)], gap=gap)

    def columns(x):
        return [x**i for i in range(5)]

    for side, fixed, band in [("low", [0, 4, 12], (8, 12)), ("high", [0, 8, 12], (0, 4))]:
        # Endpoint drifts fix the fourth node by a moment relation. Interior
        # integer contacts give a second linear system for the unknown drift.
        candidates = []
        for z in (-1, 1):
            c = solve([columns(t)[:3] for t in fixed], [-t**3 for t in fixed])+[1]
            integrals = [sum(c[i]*m(z)[i+j] for i in range(4)) for j in (0, 1)]
            candidates.append(integrals[1]/integrals[0])
        candidates.extend(range(band[0]+1, band[1]))
        accepted = []
        for t in candidates:
            if not band[0] < t < band[1]:
                continue
            xs = fixed+[t]
            A = [[x**j for x in xs]+[-slope[j]] for j in range(5)]
            w = solve(A, base)
            z = w.pop()
            if abs(z) > 1 or min(w) <= 0:
                continue
            h = sum(q for q, x in zip(w, xs) if x >= 8)
            coeff = solve([columns(x) for x in xs]+[[0, 1, 2*t, 3*t*t, 4*t**3]],
                          [int(x >= 8) for x in xs]+[0])
            f = 1 if side == "high" else -1
            good = True
            for val, (lo, hi) in enumerate(d["bands"]):
                roots = [x for x in xs+[t] if lo <= x <= hi]
                P = [f*(q-(val if i == 0 else 0)) for i, q in enumerate(coeff)]
                good &= sign_certified(P, roots, lo, hi)
            if good and all(f*(sum(map(mul, coeff, m(z0)))-h) <= 0 for z0 in (-1, 1)):
                accepted.append((h, z, coeff, sorted(zip(xs, w))))
        assert len(set(q[0] for q in accepted)) == 1
        ans[side], ans["z"+side[:2]], ans["d"+side[:2]], ans["mix"+side[:2]] = accepted[0]
    assert ans["zlo"] == 1
    return ans


def engineering():
    d = source("R06")
    n, moves = d["n"], d["moves"]
    initial = tuple((l, p, 0) for l, starts in enumerate(d["prior"]) for p in starts)
    home = []
    for l, starts in enumerate(d["prior"]):
        dist = {}
        fringe = [(0, 0)]
        while fringe:
            c, p = heappop(fringe)
            if p in dist:
                continue
            dist[p] = c
            for move in moves:
                heappush(fringe, (c+move[0], (p-move[l+1]) % n))
        home.append(max(dist[p] for p in starts))

    def all_values(correct):
        # Enumerate the reachable information graph first. Synchronous
        # shortest-horizon relaxation from goal states, no budget recursion.
        todo, graph = [initial], {}
        while todo:
            S = todo.pop()
            if S in graph:
                continue
            graph[S] = []
            if all(p == 0 for _, p, _ in S):
                continue
            for move in moves:
                options = defaultdict(set)
                for l, p, used in S:
                    q = (p+move[l+1]) % n
                    options[d["marks"][q]].add((l, q, used))
                    if correct and not used and q == d["spot"]:
                        options[0].add((l, q, 1))
                ns = [tuple(sorted(C)) for C in options.values()]
                graph[S].append(ns)
                todo.extend(ns)
        inf = 10**9
        values = {B: inf if edges else 0 for B, edges in graph.items()}
        def forced(B):
            return [min(inf, move[0]+max(values[C] for C in targets))
                    for move, targets in zip(moves, graph[B])]
        while True:
            changed = {B: min(forced(B), default=0) for B in graph}
            if values == changed:
                break
            values = changed
        return values[initial], forced(initial), len(graph)

    old, _, old_size = all_values(False)
    optimum, opening, new_size = all_values(True)
    failed = []
    stock = []
    for lot, start, _ in initial:
        todo = [(start, len(d["inherited"])-1, 0, 0, 0)]
        while todo:
            p, row, fault, count, total = todo.pop()
            if row == -1:
                if fault and p:
                    failed.append([lot, start, fault, p])
                if not fault:
                    assert p == 0
                    stock.append(total)
                continue
            j, z, o = d["inherited"][row]
            q = (p+moves[j][lot+1]) % n
            total += moves[j][0]
            count += 1
            todo.append((q, (z, o)[d["marks"][q]], fault, count, total))
            if q == d["spot"] and not fault:
                todo.append((q, z, count, count, total))
    facts = dict(full=home, stock=max(stock), original=old, opening=opening, bill=optimum,
                 exposed=len({(f[0], f[1]) for f in failed}), lower=optimum)
    return facts, sorted(failed), [old_size, new_size]


def crosscheck(key):
    math = language()
    assert math["answer"] == key["R04"]["answer"]
    assert math["samples"] == key["R04"]["samples"]
    for name in ("terms", "original"):
        old = key["R04"][name]
        assert math[name][:len(old)] == old
    phys = optical()
    ref = key["R05"]["answer"]
    for f, v in phys.items():
        if f.startswith("mix"):
            expected = sorted((Q(x, y), Q(w, d)) for x, y, w, d in ref[f])
        elif f in ("dlo", "dhi"):
            expected = [Q(x, ref[f][-1]) for x in ref[f][:-1]]
        elif f in ("variance", "poly"):
            expected = ref[f]
        else:
            expected = Q(*ref[f])
        assert v == expected, (f, v, expected)
    eng, failures, sizes = engineering()
    assert failures == sorted(key["R06"]["failures"])
    for name, v in eng.items():
        assert key["R06"]["answer"][name] == v
    return sizes


if __name__ == "__main__":
    key = json.loads(Path(__file__).with_name("truth.json").read_bytes())
    print("All second derivations agree. Reachable graph sizes", crosscheck(key))
