"""Construct the three keys from the packet bytes alone. Standard library."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb, lcm, prod
from pathlib import Path
import json


def data(task):
    text = Path(__file__).with_name(task + ".txt").read_text(encoding="utf8")
    return json.loads(text.split("\nData\n")[1].splitlines()[0])


def automaton(forbidden):
    prefixes = {w[:k] for w in forbidden for k in range(len(w))}
    states = sorted(x for x in prefixes if all(w not in x for w in forbidden))

    def go(s):
        if any(s.endswith(w) for w in forbidden):
            return -1
        return states.index(max((x for x in states if s.endswith(x)), key=len))

    T = [[go(s+c) for c in "01"] for s in states]
    G = [[i for i in row if i != -1] for row in T]
    return T, G


def traces(G, K):
    n = len(G)
    F = [0]*K
    for i in range(n):
        v = [int(j == i) for j in range(n)]
        for k in range(K):
            v = [sum(map(v.__getitem__, row)) for row in G]
            F[k] += v[i]
    return F


def recurrence(F, p):
    # Berlekamp-Massey, then a determinant via row operations
    c, b, L, k, last = [1], [1], 0, 1, 1
    for i in range(len(F)):
        delta = sum(r*F[i-j] for j, r in enumerate(c)) % p
        if delta:
            prev = c[:]
            c += [0]*max(0, len(b)+k-len(c))
            for j, r in enumerate(b):
                c[k+j] = (c[k+j]-delta*pow(last, -1, p)*r) % p
            if 2*L <= i:
                L, b, last, k = i+1-L, prev, delta, 1
                continue
        k += 1
    mat = [[F[i+j] % p for j in range(L)] for i in range(L)]
    det = 1
    for i in range(L):
        j = next(j for j in range(i, L) if mat[j][i])
        if i != j:
            mat[i], mat[j] = mat[j], mat[i]
            det *= -1
        det *= mat[i][i]
        for j in range(i+1, L):
            a = mat[j][i]*pow(mat[i][i], -1, p)
            mat[j] = [(y-a*x) % p for x, y in zip(mat[i], mat[j])]
    return [(-v) % p for v in c[1:]], det % p


def jump(F, modulus):
    # Newton identities recover det(I-z A) from the first traces.
    coeff = [1]
    for k in range(1, len(F)+1):
        s = -sum(c*F[k-j-1] for j, c in enumerate(coeff))
        assert s % k == 0
        coeff.append(s//k)
    D = len(F)
    tail = [(i, -c) for i, c in enumerate(coeff) if i and c]

    def multiply(x, y):
        z = [0]*(2*D-1)
        for i, a in enumerate(x):
            if a:
                for j, b in enumerate(y):
                    z[i+j] += a*b
        for i in range(len(z)-1, D-1, -1):
            a = z[i] % modulus
            if a:
                for j, c in tail:
                    z[i-j] += a*c
        return [v % modulus for v in z[:D]]

    @cache
    def power(k):
        if k < D:
            return [int(i == k) for i in range(D)]
        y = power(k//2)
        z = multiply(y, y)
        return multiply(z, power(1)) if k % 2 else z

    return lambda seq, k: sum(a*b for a, b in zip(seq, power(k))) % modulus


def reflection_seeds(forbidden, T, G):
    # Split each long independent half into seam windows and a free middle.
    w = max(map(len, forbidden))-1
    words = [s for i in range(2**w) if
             all(y not in (s := format(i, f"0{w}b")) for y in forbidden)]

    def seam(word, vertex):
        palindrome = word + word[::-1][vertex:]
        return all(y not in palindrome for y in forbidden)

    def read(i, word):
        for bit in word:
            i = T[i][int(bit)]
            if i == -1:
                break
        return i

    left, right = {}, {}
    for t in (0, 1):
        left[t] = [read(0, s) for s in words if seam(s[::-1], t)]
        endings = [s for s in words if seam(s, t)]
        right[t] = [sum(read(i, s) != -1 for s in endings) for i in range(len(G))]
    seeds = {}
    for a, b in ((0, 0), (1, 0), (1, 1)):
        v = right[b]
        seeds[a, b] = []
        for _ in G:
            seeds[a, b].append(sum(v[i] for i in left[a]))
            v = [sum(v[j] for j in row) for row in G]
    return seeds, 2*w


def divisors(N):
    factors = []
    i = 2
    while N > 1:
        if N % i == 0:
            factors.append(i)
            while N % i == 0:
                N //= i
        i += 1
    for flags in product((0, 1), repeat=len(factors)):
        yield prod(x**k for x, k in zip(factors, flags)), (-1)**sum(flags)


def language():
    d = data("R04")
    N, M = d["N"], d["M"]
    old = [s for b in d["blocks"] for s in (b, b[::-1])]
    new = old + [d["add"], d["add"][::-1]]
    T, G = automaton(new)
    _, G0 = automaton(old)
    F0 = traces(G0, 2*len(G0))
    F = traces(G, 200)
    first = next(i+1 for i, (x, y) in enumerate(zip(F0, F)) if x != y)

    def removed(w):
        x = w*2
        return all(b not in x for b in old) and any(b in x for b in new)

    a = dict(anchor=F[d["anchor"]-1], first=[first, F0[first-1], F[first-1]],
             lost=next(w for i in range(2**first)
                       if removed(w := format(i, f"0{first}b"))),
             old=[len(recurrence(F0, p)[0]) for p in (2, 3)])
    for p in (2, 3):
        a[f"c{p}"], a[f"h{p}"] = recurrence(F, p)

    mod = 2*M*N
    advance = jump(F[:len(G)], mod)
    seeds, shift = reflection_seeds(new, T, G)

    def axes(n):
        if n % 2:
            v = advance(seeds[1, 0], (n+1)//2-shift)
            return [v, v]
        return [advance(seeds[t, t], n//2+t-shift) for t in (1, 0)]

    a["raw"] = advance(F, N-1)
    a["axes"] = [v % (4*M) for v in axes(N)]
    labeled = twice_symmetric = 0
    samples = []
    for m, mu in divisors(N):
        n = N//m
        f = advance(F, n-1)
        x, y = axes(n)
        samples.append([n, f, x % (4*M), y % (4*M)])
        labeled += mu*f
        twice_symmetric += mu*(x+y)
    assert labeled % N == twice_symmetric % 2 == 0
    a["necklaces"] = labeled//N % (2*M)
    a["symmetric"] = twice_symmetric//2 % (2*M)
    both = a["necklaces"]+a["symmetric"]
    assert not both % 2
    a["bracelets"] = both//2 % M
    return dict(answer=a, terms=F, original=F0, samples=sorted(samples))


def coefficients(roots):
    a = [Q(1)]
    for x in roots:
        a = [u-v*x for u, v in zip([0]+a, a+[0])]
    return a


def moment(c, m):
    return sum(x*y for x, y in zip(c, m))


def complement(c):
    return [sum(a*comb(i, j)*12**(i-j)*(-1)**j
                for i, a in enumerate(c) if i >= j) for j in range(len(c))]


def frac(x):
    return [x.numerator, x.denominator]


def optical():
    d = data("R05")
    def moments(z, mirror=False):
        m = [Q(a+b*z, d["divisor"]) for a, b in d["corrected"]]
        if not mirror:
            return m
        return [moment(complement([0]*i+[1]), m) for i in range(5)]

    _, m, m2, m3, _ = d["original"]
    var = m2-m*m
    v = Q(m*m2-m3, var)
    u = -m2-v*m
    roots = [i for i in range(13) if i*i+v*i+u == 0]
    assert u.denominator == v.denominator == 1 and len(roots) == 2
    q2 = coefficients(roots*2)
    assert moment(q2, d["original"]) == 0
    ends = [-1, 1]
    a = dict(variance=var, old=frac(Q(m-roots[0], roots[1]-roots[0])),
             poly=[int(u), int(v)], gap=frac(min(moment(q2, moments(z)) for z in ends)))
    # A quartic majorant touching at 0,t,t,8,12. Its reflection bounds
    # the other side. A stationary choice has zero drift coefficient.
    def majorant(t):
        A, B = 8*(8-t)**2, 12*(12-t)**2
        v = (12*B-8*A)/(B-A)
        return [-x/(A*(v-8)) for x in coefficients([0, t, t, v])]

    def make(side):
        mirror = side == "lo"
        def equation(t, z):
            return moment(coefficients([0, t, 8, 12]), moments(z, mirror))

        zs = [Q(x) for x in ends]
        for den in range(1, 11):
            for num in range(1, 4*den):
                t = Q(num, den)
                c = majorant(t)
                if moment(c, moments(0, mirror)) == moment(c, moments(1, mirror)):
                    zs.append(equation(t, 0)/(equation(t, 0)-equation(t, 1)))
        for z in zs:
            if abs(z) > 1:
                continue
            t = equation(0, z)/(equation(0, z)-equation(1, z))
            if not 0 < t < 4:
                continue
            c = majorant(t)
            if max(moment(c, moments(k, mirror)) for k in ends) != moment(c, moments(z, mirror)):
                continue
            xs = [0, t, 8, 12]
            mix = []
            for x in xs:
                rest = [j for j in xs if j != x]
                w = moment(coefficients(rest), moments(z, mirror))/prod(x-j for j in rest)
                assert w > 0
                mix.append(frac(12-x if mirror else x)+frac(w))
            if mirror:
                c = [-k for k in complement(c)]
                c[0] += 1
            D = lcm(*(q.denominator for q in c))
            a["low" if mirror else "high"] = frac(moment(c, moments(z)))
            a["d"+side] = [int(q*D) for q in c]+[D]
            a["z"+side] = frac(z)
            a["mix"+side] = mix
            return
        raise ValueError("no matching pair")
    make("lo")
    make("hi")
    return dict(answer=a)


def tray():
    d = data("R06")
    n, moves = d["n"], d["moves"]
    starts = [(l, p) for l, ps in enumerate(d["prior"]) for p in ps]

    def run(l, p, fault=0):
        total = k = 0
        i = len(d["inherited"])-1
        while i != -1:
            j, no, yes = d["inherited"][i]
            k += 1
            total += moves[j][0]
            p = (p+moves[j][l+1]) % n
            if fault == k and p != d["spot"]:
                return None
            i = yes if d["marks"][p] and k != fault else no
        return (total, p) if k >= fault else None

    bad = [[l, p, k, r[1]] for l, p in starts for k in range(1, len(d["inherited"])+1)
           if (r := run(l, p, k)) and r[1] != 0]
    stock = [run(l, p) for l, p in starts]
    full = []
    for l, ps in enumerate(d["prior"]):
        dist = [0]+[1000]*(n-1)
        for _ in range(n):
            dist = [min([dist[p]]+[move[0]+dist[(p+move[l+1]) % n]
                                  for move in moves]) for p in range(n)]
        full.append(max(dist[p] for p in ps))

    start = frozenset((l, p, 0) for l, p in starts)

    def mask(B):
        return sum(1 << (p+n*(l+2*e)) for l, p, e in B)

    @cache
    def children(B, j, corrected):
        out = [set(), set()]
        for l, p, e in B:
            q = (p+moves[j][l+1]) % n
            out[d["marks"][q]].add((l, q, e))
            if corrected and not e and q == d["spot"]:
                out[0].add((l, q, 1))
        return [frozenset(s) for s in out if s]

    @cache
    def decision(B, b, corrected):
        if all(p == 0 for _, p, _ in B):
            return -1
        for j, move in enumerate(moves):
            if move[0] <= b and all(decision(C, b-move[0], corrected) is not None
                                    for C in children(B, j, corrected)):
                return j
        return None

    def cost(B, corrig=True):
        return next(k for k in range(101) if decision(B, k, corrig) is not None)

    old, optimum = cost(start, False), cost(start)
    opening = [move[0]+max(map(cost, children(start, j, True)))
               for j, move in enumerate(moves)]
    upper, lower = {}, {}

    def win(B):
        j = decision(B, cost(B), True)
        if j == -1 or B in upper:
            return
        upper[B] = j
        for C in children(B, j, True):
            win(C)

    def lose(B, k):
        if lower.get(B, -1) >= k:
            return
        lower[B] = k
        for j, move in enumerate(moves):
            if move[0] <= k:
                b = k-move[0]
                lose(next(C for C in children(B, j, True) if decision(C, b, True) is None), b)

    win(start)
    lose(start, optimum-1)
    a = dict(full=full, stock=-1 if any(p for _, p in stock) else max(t for t, _ in stock),
             original=old, exposed=len({tuple(b[:2]) for b in bad}), failure=bad[0],
             opening=opening, policy=sorted([mask(B), v] for B, v in upper.items()),
             bill=optimum, lower=optimum, refute=sorted([mask(B), v] for B, v in lower.items()))
    return dict(answer=a, failures=bad)


def build():
    return {"R04": language(), "R05": optical(), "R06": tray()}


if __name__ == "__main__":
    print(json.dumps(build(), sort_keys=True, indent=2))
