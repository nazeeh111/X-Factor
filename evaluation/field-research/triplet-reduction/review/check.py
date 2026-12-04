#!/usr/bin/env python3
"""Independent exact checker; Python standard library only.

Inputs: the raw attributed witness JSON. No implementation, proof, or notes from
the witness author are imported. Fractions control every mathematical decision.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from pathlib import Path
import hashlib
import json
import sys


def need(condition, label):
    if not condition:
        raise AssertionError(label)


def pmul(a, b):
    c = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def characteristic(m):
    """det(t I - M), ascending coefficients, direct Leibniz expansion."""
    size = len(m)
    out = [F(0)] * (size + 1)
    for perm in permutations(range(size)):
        inversions = sum(perm[i] > perm[j]
                         for i in range(size) for j in range(i + 1, size))
        term = [F((-1) ** inversions)]
        for i, j in enumerate(perm):
            term = pmul(term, [-m[i][j], F(1)] if i == j else [-m[i][j]])
        for i, value in enumerate(term):
            out[i] += value
    return out


def main():
    default = Path(__file__).resolve().parent.parent / 'omega-witness.json'
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    raw = path.read_bytes()
    data = json.loads(raw)
    need(data['energy_unit'] == 'ln(16)', 'energy unit')
    need(F(data['bath_inverse_temperature']) == 1, 'bath inverse temperature')
    n = data['energy_multipliers']
    need(n == [0, 1, 2, 64], 'strict ordered energy multipliers')
    base = F(data['bath_base'])
    need(base == F(1, 16), 'bath Boltzmann base')
    w = [base ** power for power in n]
    g = [F(value) for value in data['g']]
    need(len(g) == 4, 'four g components')
    mu = sum(x*y for x, y in zip(w, g)) / sum(w)
    r = w[3]
    pairs = list(combinations(range(4), 2))
    coefficients = data['down_rate_coefficients_for_1_mu_r']
    need(len(coefficients) == 6 and all(len(row) == 3 for row in coefficients),
         'six lexicographic affine coefficient triples')
    down = {pair: sum(F(c)*x for c, x in zip(row, [F(1), mu, r]))
            for pair, row in zip(pairs, coefficients)}
    m = [[F(0)] * 4 for _ in range(4)]
    for (i, j), value in down.items():
        m[i][j] = value
        m[j][i] = value * w[j] / w[i]
    for j in range(4):
        m[j][j] = -sum(m[i][j] for i in range(4) if i != j)
    need(all(m[i][j] > 0 for i in range(4) for j in range(4) if i != j),
         'all twelve rates strictly positive')
    need(all(sum(m[i][j] for i in range(4)) == 0 for j in range(4)),
         'column-conservative generator, S10 convention')
    need(all(m[i][j]*w[j] == m[j][i]*w[i]
             for i in range(4) for j in range(4)), 'exact detailed balance')
    need(all(sum(m[i][j]*w[j] for j in range(4)) == 0 for i in range(4)),
         'stationary bath weights')

    f = [value - mu for value in g]
    need(sum(x*y for x, y in zip(w, f)) == 0, 'bath-centered left mode')
    need(all(sum(m[i][j]*f[i] for i in range(4)) == -f[j]
             for j in range(4)), 'M transpose f = -f')
    v = [w[i]*f[i] for i in range(4)]
    need(all(sum(m[i][j]*v[j] for j in range(4)) == -v[i]
             for i in range(4)), 'right slow eigenvector diag(w) f')
    normalization = sum(w[i]*f[i]**2 for i in range(4))
    need(normalization > 0, 'nonzero projection normalization')

    char = characteristic(m)
    # det(t I-M) = t(t+1)(t^2+s t+p).
    s = char[3] - 1
    p = char[1]
    need(char == [F(0), p, p+s, s+1, F(1)], 'exact characteristic factorization')
    discriminant = s*s - 4*p
    need(s > 2 and p > 0 and 1-s+p > 0 and discriminant > 0,
         'zero simple, -1 simple and slowest, other two real distinct below -1')
    q = lambda t: t*t + s*t + p
    need(q(F(-2452, 1000)) > 0 > q(F(-2451, 1000)), 'fast root bracket')
    need(q(F(-2136, 1000)) < 0 < q(F(-2135, 1000)), 'middle root bracket')

    triplets = []
    for i, j, k in combinations(range(4), 3):
        a, b, c = down[i, j], down[i, k], down[j, k]
        z, u, vv = w[j]/w[i], w[k]/w[i], w[k]/w[j]
        kval = (b+c)/(a*(1+z))
        # Eq.3 / S11-S14: signed LHS minus RHS for each branch.
        upper = b*(1+u/2) - c*(1+vv/2) - a*(1-z)
        lower = b*z - c
        need(kval != 1, 'no branch-boundary ambiguity')
        need(upper < 0 and lower < 0, 'strict failure of BOTH inequalities')
        triplets.append({'levels': [i+1, j+1, k+1], 'k_approx': float(kval),
                         'branch': 'k>1' if kval > 1 else 'k<1',
                         'upper_margin_approx': float(upper),
                         'lower_margin_approx': float(lower),
                         'both_margins_strictly_negative_exact': True})

    def overlap(x):
        weights = [x**power for power in n]
        return sum(a*b for a, b in zip(g, weights))/sum(weights) - mu

    hot = F(data['initial_hot_base'])
    cooler = F(data['initial_cooler_base'])
    need(base < cooler < hot < 1, 'both witness states on positive-temperature hot side')
    hb, hc, hh, h0 = overlap(base), overlap(cooler), overlap(hot), overlap(F(1))
    need(hb == 0 and hc > hh > h0 > 0,
         'interior overlap strictly exceeds BOTH closed-hot-interval endpoints')
    # H is continuous on [base,1], because its denominator is strictly positive.
    # |H| attains a maximum, and endpoint inequalities force every maximizer
    # into (base,1). There |H| is smooth since its maximum is positive; hence
    # derivative in x, and therefore beta=-log(x)/log(16), vanishes.
    # b2=H/normalization for v=diag(w)f. Thus the same maximum holds for |b2|.
    report = {
        'status': 'PASS: all mathematical decisions use exact rational arithmetic',
        'fixture_sha256': hashlib.sha256(raw).hexdigest(),
        'attribution_from_fixture': data['source'],
        'rate_count_positive': 12,
        'minimum_down_rate': str(min(down.values())),
        'spectrum': {'factor': 't(t+1)(t^2+s*t+p)', 's_exact': str(s), 'p_exact': str(p),
                     's_approx': float(s), 'p_approx': float(p),
                     'q_minus_one_approx': float(1-s+p),
                     'discriminant_approx': float(discriminant),
                     'other_root_brackets': ['(-2.452,-2.451)', '(-2.136,-2.135)'],
                     'all_four_eigenvalues_distinct_exact': True},
        'triplets': triplets,
        'overlap_H_approx': {'bath': float(hb), 'cooler_supplied': float(hc),
                            'hot_supplied': float(hh), 'infinite_temperature_boundary': float(h0)},
        'hot_maximum': 'proved in 0<beta_in<1 by exact interior-versus-both-endpoints comparison',
        'proof_scope': 'finite-temperature rational witness; no author implementation or formalization audited'
    }
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
