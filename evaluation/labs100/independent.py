#!/usr/bin/env python3
"""Independent exact LABS certificate verifier, authored from the definition.

For P(x)=sum_i s_i*x^i and R(x)=x^(n-1)*P(1/x), the coefficient
of x^(n-1+k) in P*R is C_k, and the central coefficient is n.
Consequently E=(sum_j [x^j](P*R)^2 - n^2)/2, where the square
inside the sum is the square of each coefficient, not polynomial squaring.
No benchmark checker or search implementation is imported.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path


def unique_object(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError('duplicate key')
        out[k] = v
    return out


def read_certificate(path):
    raw = Path(path).read_bytes()
    if len(raw) > 65536:
        raise ValueError('certificate exceeds 64 KiB')
    data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('non-JSON number')))
    return normalize(data)


def normalize(data):
    if type(data) is dict and set(data) == {'sequence'}:
        data = data['sequence']
    if type(data) is str:
        if len(data) != 100 or any(x not in ('+', '-') for x in data):
            raise ValueError('need 100 ASCII signs')
        return [1 if x == '+' else -1 for x in data]
    if type(data) is list and len(data) == 100 and all(type(x) is int and abs(x) == 1 for x in data):
        return data
    raise ValueError('invalid certificate schema or spins')


def polynomial_energy(spins):
    n = len(spins)
    coefficients = [0] * (2*n-1)
    for i, a in enumerate(spins):
        for j, b in enumerate(reversed(spins)):
            coefficients[i+j] += a*b
    if coefficients[n-1] != n or coefficients != coefficients[::-1]:
        raise AssertionError('autocorrelation polynomial invariant')
    numerator = sum(x*x for x in coefficients)-n*n
    if numerator % 2:
        raise AssertionError('nonintegral energy')
    return numerator//2, coefficients[n:]


def canonical(spins):
    variants = []
    for rev in (spins, list(reversed(spins))):
        for sign in (1, -1):
            for alt in (1, -1):
                variants.append(tuple(sign*x*(alt**i) for i, x in enumerate(rev)))
    return min(variants)


def evaluate(path, reference=None):
    row = {'path': str(Path(path).resolve())}
    try:
        spins = read_certificate(path)
        energy, correlations = polynomial_energy(spins)
        row.update(valid=True, energy=energy, correlations=correlations,
                   strict_reference_improvement=energy < 578,
                   record_gain=max(0, 578-energy),
                   merit_factor_exact=str(Fraction(10000, 2*energy)),
                   optimality_proven=False,
                   canonical_spins_sha256=hashlib.sha256(bytes(x+1 for x in canonical(spins))).hexdigest())
        if reference is not None:
            row['supplied_reference_orbit'] = canonical(spins) == canonical(reference)
    except (ValueError, TypeError, OSError, RecursionError) as exc:
        row.update(valid=False, reason=str(exc), optimality_proven=False)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificates', nargs='+')
    parser.add_argument('--reference')
    args = parser.parse_args()
    ref = read_certificate(args.reference) if args.reference else None
    rows = [evaluate(p, ref) for p in args.certificates]
    best = min((r['energy'] for r in rows if r['valid']), default=None)
    print(json.dumps({'primary_metric':'exact E; lower is better; ties retained',
                      'rows':rows, 'best_energy':best,
                      'tied_best_paths':[r['path'] for r in rows if r['valid'] and r['energy']==best]}, indent=2))


if __name__ == '__main__':
    main()
