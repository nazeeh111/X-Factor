#!/usr/bin/env python3
"""Exact author-visible mathematical checker; no third-party dependencies.

CLI: python3 checker.py certificate.json
Adapter: python3 checker.py --xfactor < request.json
Request: {"objective":"...", "response":{"certificate":{"sequence":"..."}}}
Same mathematical checker in both modes. A construction is not an optimality proof.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

N = 100
REFERENCE_ENERGY = 578
MAX_BYTES = 65536


def no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key: ' + key)
        obj[key] = value
    return obj


def load_json(raw):
    if len(raw.encode('utf-8')) > MAX_BYTES:
        raise ValueError('certificate exceeds 64 KiB')
    return json.loads(raw, object_pairs_hook=no_duplicate_keys)


def parse_sequence(certificate):
    if isinstance(certificate, str):
        # A literal sequence is supported for native framework certificate fields.
        sequence = certificate
    elif isinstance(certificate, dict) and set(certificate) == {'sequence'}:
        sequence = certificate['sequence']
    else:
        raise ValueError('certificate must contain exactly a sequence field')
    if isinstance(sequence, list):
        if len(sequence) != N or any(type(x) is not int or x not in (-1, 1) for x in sequence):
            raise ValueError('spin list must contain 100 integers in {-1,+1}')
        sequence = ''.join('+' if x == 1 else '-' for x in sequence)
    if not isinstance(sequence, str) or len(sequence) != N or set(sequence) - {'+', '-'}:
        raise ValueError('sequence must have exactly 100 ASCII + or - characters')
    return sequence


def direct_correlations(sequence):
    spins = [1 if c == '+' else -1 for c in sequence]
    return [sum(spins[i] * spins[i+k] for i in range(N-k)) for k in range(1, N)]


def xor_correlations(sequence):
    # Independently derived representation: unequal pairs contribute -1,
    # equal pairs +1, hence C_k = (N-k) - 2 * Hamming(prefix,suffix).
    bits = sum((c == '+') << i for i, c in enumerate(sequence))
    return [(N-k) - 2 * ((bits ^ (bits >> k)) & ((1 << (N-k))-1)).bit_count()
            for k in range(1, N)]


def orbit(sequence):
    variants = set()
    for seq in (sequence, sequence[::-1]):
        for alternate in (False, True):
            t = ''.join(('-' if c == '+' else '+') if alternate and i % 2 else c
                        for i, c in enumerate(seq))
            variants.add(t)
            variants.add(''.join('-' if c == '+' else '+' for c in t))
    return variants


def assess(certificate):
    sequence = parse_sequence(certificate)
    correlations = direct_correlations(sequence)
    independent = xor_correlations(sequence)
    if correlations != independent:
        raise RuntimeError('independent mathematical representations disagree')
    energy = sum(c*c for c in correlations)
    if energy % 4 != 2:
        raise RuntimeError('parity invariant violated')
    baseline = parse_sequence(load_json(Path(__file__).with_name('baseline.json').read_text()))
    canonical = min(orbit(sequence))
    return {
        'valid': True, 'verified': True, 'accepted': True, 'status': 'verified',
        'classification': 'construction_upper_bound_only',
        'energy': energy, 'minimum_energy_upper_bound': min(REFERENCE_ENERGY, energy),
        'reference_energy': REFERENCE_ENERGY,
        'record_gain': max(0, REFERENCE_ENERGY-energy),
        'strict_reference_improvement': energy < REFERENCE_ENERGY,
        'supplied_reference_orbit': canonical == min(orbit(baseline)),
        'merit_factor_exact': str(Fraction(N*N, 2*energy)),
        'canonical_sequence_sha256': hashlib.sha256(canonical.encode()).hexdigest(),
        'correlations': correlations,
        'optimality_proven': False,
        'interpretation': 'Certificate proves an achievable construction bound; it does not prove unrestricted optimality.'
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', nargs='?', help='JSON file; stdin when omitted')
    parser.add_argument('--xfactor', action='store_true', help='unwrap objective/response/certificate request')
    args = parser.parse_args()
    try:
        raw = Path(args.certificate).read_text() if args.certificate else sys.stdin.read(MAX_BYTES+1)
        data = load_json(raw)
        if args.xfactor:
            if not isinstance(data, dict) or not isinstance(data.get('response'), dict):
                raise ValueError('adapter requires response object')
            data = data['response']['certificate']
        result = assess(data)
        code = 0
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        result = {'valid': False, 'verified': False, 'accepted': False,
                  'status': 'rejected', 'reason': str(exc), 'optimality_proven': False}
        code = 1
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
