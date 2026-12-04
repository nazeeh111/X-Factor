#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Pinned finite covering exclusions; no study runner or third-party packages."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import combinations
import json
from math import comb
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

FINGERPRINTS = {
    'incumbent': 'f8af736e0ae05a215ad38a7f2c647fa585319c4beeb3d7aaaaf2561b2d2d55b4',
    'near129': '75bff7c4ff2c9bc9a76a9b536a721a4988b288a6d543555ed63f643d89f86c2b',
}

def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path, label):
    require(path.suffix.lower() == '.txt', 'Input must be a scientific .txt block file')
    raw = path.read_bytes()
    rows = []
    for number, line in enumerate(raw.decode('ascii').splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        require(len(fields) == 24 and all(x.isdecimal() for x in fields),
                f'{label}: malformed row {number}')
        row = tuple(sorted(map(int, fields)))
        require(len(set(row)) == 24 and row[0] >= 1 and row[-1] <= 85,
                f'{label}: invalid point set at row {number}')
        rows.append(row)
    require(rows and len(rows) == len(set(rows)), f'{label}: empty or duplicated rows')
    canonical = ''.join(' '.join(map(str, r)) + '\n' for r in sorted(rows)).encode('ascii')
    fingerprint = hashlib.sha256(canonical).hexdigest()
    require(fingerprint == FINGERPRINTS[label], f'{label}: family fingerprint outside checked scope')
    return rows, {'file_sha256': hashlib.sha256(raw).hexdigest(), 'family_sha256': fingerprint}


def covering_owners(rows):
    incidence = [0] * 85
    for i, row in enumerate(rows):
        for p in row:
            incidence[p - 1] |= 1 << i
    return {t: incidence[t[0]] & incidence[t[1]] & incidence[t[2]]
            for t in combinations(range(85), 3)}


def graph(triples, n=85):
    links = [0] * n
    for triple in triples:
        for p, q in combinations(triple, 2):
            links[p] |= 1 << q
            links[q] |= 1 << p
    return links


def points(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def relaxation(links, bins, capacity=24):
    """False is a proof of obstruction; True is only inconclusive.

    Enumerate points permitted to occur more than their singleton minimum,
    then assign forced connected-component supports into capacity-limited bins.
    The test deliberately drops remaining pair/triple constraints.
    """
    minimum = [(m.bit_count() + capacity - 2) // (capacity - 1) for m in links]
    limit = bins * capacity
    base = sum(minimum)
    if base > limit:
        return False, {'base': base, 'reason': 'degree', 'states': 0}
    singles = sum(1 << p for p, v in enumerate(minimum) if v == 1)
    available = singles
    matching = 0
    # A different deterministic order from the submitted greedy matching.
    for p in reversed(list(points(singles))):
        if not available & (1 << p):
            continue
        for q in points(available & links[p] & ~(1 << p)):
            if (links[p] | links[q]).bit_count() > capacity:
                matching += 1
                available &= ~((1 << p) | (1 << q))
                break
    if base + matching > limit:
        return False, {'base': base, 'matching': matching, 'reason': 'disjoint conflicts', 'states': 0}
    slack = limit - base
    states = 0

    @lru_cache(None)
    def promote(promoted):
        nonlocal states
        states += 1
        active = singles & ~promoted
        unseen = active
        supports = []
        while unseen:
            start = unseen & -unseen
            component = frontier = start
            unseen ^= start
            support = start
            while frontier:
                p = next(points(frontier))
                frontier ^= 1 << p
                support |= links[p]
                extra = links[p] & unseen
                component |= extra
                frontier |= extra
                unseen &= ~extra
            if support.bit_count() > capacity:
                if promoted.bit_count() == slack:
                    return False
                return any(promote(promoted | (1 << p)) for p in points(component))
            supports.append(support)
        supports.sort(key=int.bit_count, reverse=True)

        @lru_cache(None)
        def place(i, contents):
            if i == len(supports):
                occurrences = [sum(bool(b & (1 << p)) for b in contents) for p in range(len(links))]
                return sum(max(occurrences[p], minimum[p] + bool(promoted & (1 << p)))
                           for p in range(len(links))) <= limit
            previous = None
            for j, old in enumerate(contents):
                if old == previous:
                    continue
                previous = old
                new = old | supports[i]
                if new.bit_count() > capacity:
                    continue
                if any(new & other & active for k, other in enumerate(contents) if k != j):
                    continue
                if place(i + 1, tuple(sorted(contents[:j] + (new,) + contents[j + 1:]))):
                    return True
            return False

        if place(0, (0,) * bins):
            return True
        return promoted.bit_count() < slack and any(promote(promoted | (1 << p)) for p in points(active))

    feasible = promote(0)
    return feasible, {'base': base, 'slack': slack, 'reason': 'packing', 'states': states}


def controls():
    cases = [
        ('feasible_K24_one_bin', combinations(range(24), 3), 24, 1, 24, True, 24),
        ('impossible_K25_one_bin', combinations(range(25), 3), 25, 1, 24, False, 50),
        ('relaxation_false_positive_K26_three_bins', combinations(range(26), 3), 26, 3, 24, True, 52),
        ('packing_rejects_five_K4_in_four_size5_bins',
         (t for i in range(5) for t in combinations(range(4*i, 4*(i+1)), 3)), 20, 4, 5, False, 20),
        ('feasible_two_overlapping_K24',
         (t for row in [range(24), range(23, 47)] for t in combinations(row, 3)), 47, 2, 24, True, 48),
        ('feasible_requiring_singleton_promotion',
         list(combinations(range(23), 3)) + list(combinations(range(23, 46), 3))
         + [(0, 1, 46), (23, 24, 46)], 47, 2, 24, True, 47),
    ]
    result = {}
    for name, edges, n, bins, k, expected, expected_base in cases:
        feasible, detail = relaxation(graph(edges, n), bins, k)
        require(feasible == expected and detail['base'] == expected_base, f'Control failed: {name}')
        result[name] = {'relaxation_feasible': feasible, 'appearance_bound': detail['base'],
                        'available': bins*k}
    return result


def screen(binary, source, rows, maxcut, offset, timeout):
    output = subprocess.run([str(binary), str(source), str(maxcut), str(offset)],
                            check=True, capture_output=True, text=True, timeout=timeout).stdout
    totals = {}
    survivors = []
    for line in output.splitlines():
        fields = line.split()
        if fields[0] == 'TOTAL':
            cut, tested, excluded, minimum, capacity = map(int, fields[1:])
            require(cut not in totals, 'Duplicate screen total')
            totals[cut] = {'tested': tested, 'degree_excluded': excluded,
                           'minimum_appearance_bound': minimum, 'available': capacity}
        elif fields[0] == 'SURVIVE':
            cut, bound, *indices = map(int, fields[1:])
            require(len(indices) == cut and len(set(indices)) == cut
                    and min(indices) >= 1 and max(indices) <= len(rows), 'Malformed survivor')
            survivors.append((cut, bound, tuple(indices)))
        else:
            raise ValueError('Unrecognized screen output')
    require(set(totals) == set(range(1, maxcut+1)), 'Missing screen total')
    require(len(set((r, indices) for r, _, indices in survivors)) == len(survivors), 'Duplicate survivor')
    for r, t in totals.items():
        require(t['tested'] == comb(len(rows), r) and t['available'] == 24*(r-offset), 'Incomplete screen')
        require(sum(cut == r for cut, _, _ in survivors) == t['tested']-t['degree_excluded'],
                'Survivor count mismatch')
    return totals, survivors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--incumbent', type=Path, help='Pinned complete 75-row .txt file')
    parser.add_argument('--near129', type=Path, help='Pinned 74-row, 129-deficit .txt file')
    parser.add_argument('--compiler', default='c++', help='Clang or GCC C++17 driver')
    parser.add_argument('--timeout', type=float, default=120, help='Seconds per compiler/screen call')
    parser.add_argument('--controls-only', action='store_true')
    args = parser.parse_args()
    result = {'schema': 1, 'controls': controls()}
    if args.controls_only:
        require(args.incumbent is None and args.near129 is None, 'Controls-only accepts no data paths')
    else:
        require(args.incumbent is not None and args.near129 is not None, 'Supply both --incumbent and --near129')
        require(args.timeout > 0, 'Timeout must be positive')
        inputs = {}
        for label in ['incumbent', 'near129']:
            rows, provenance = load(getattr(args, label).resolve(), label)
            owners = covering_owners(rows)
            missing = sum(not m for m in owners.values())
            require((len(rows), missing) == ((75, 0) if label == 'incumbent' else (74, 129)),
                    f'{label}: unexpected coverage')
            inputs[label] = (rows, owners, provenance | {'blocks': len(rows), 'missing_triples': missing})
        here = Path(__file__).resolve().parent
        # All transient build state is confined to this portable package and removed.
        with tempfile.TemporaryDirectory(prefix='.replay-', dir=here) as temp:
            binary = Path(temp) / 'degree_screen'
            subprocess.run([args.compiler, '-O3', '-std=c++17', str(here/'degree_screen.cpp'), '-o', str(binary)],
                           check=True, capture_output=True, text=True, timeout=args.timeout)
            result['exclusions'] = {}
            for label, maxcut, offset in [('incumbent', 5, 1), ('near129', 3, 0)]:
                rows, owners, provenance = inputs[label]
                normalized = Path(temp) / (label + '.txt')
                normalized.write_text(''.join(' '.join(map(str, row)) + '\n' for row in rows), encoding='ascii')
                totals, survivors = screen(binary, normalized, rows, maxcut, offset, args.timeout)
                expected_minima = [24, 42, 59, 75, 89] if label == 'incumbent' else [60, 70, 85]
                require([totals[r]['minimum_appearance_bound'] for r in range(1,maxcut+1)] == expected_minima,
                        'Unexpected appearance minima')
                require(len(survivors) == (737 if label == 'incumbent' else 0), 'Unexpected hard-case count')
                stages = Counter()
                states = 0
                for cut, _, indices in survivors:
                    removed = sum(1 << (i-1) for i in indices)
                    edges = [t for t, m in owners.items() if not m & ~removed]
                    feasible, detail = relaxation(graph(edges), cut-offset)
                    require(not feasible, 'Unexcluded removal set; theorem not established')
                    stages[detail['reason']] += 1
                    states += detail['states']
                require(stages == (Counter({'degree': 106, 'disjoint conflicts': 613, 'packing': 18})
                                   if label == 'incumbent' else Counter()), 'Unexpected exclusion stages')
                require(states == (40628 if label == 'incumbent' else 0), 'Unexpected promotion-state count')
                result['exclusions'][label] = provenance | {
                    'screen': totals, 'hard_cases': len(survivors),
                    'hard_cases_excluded_by': dict(stages), 'promotion_states': states,
                    'total_removal_sets_excluded': sum(t['tested'] for t in totals.values()),
                    'scope': 'exact input family; arbitrary size-24 replacement rows; other rows fixed',
                    'replacements_for_r_removed': 'r-1' if offset else 'r',
                }
        result['runtime'] = {'python': platform.python_version(), 'system': platform.system(),
                             'machine': platform.machine(), 'compiler': args.compiler}
    result['status'] = 'verified'
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, UnicodeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'failed', 'detail': str(exc)}), file=sys.stderr)
        sys.exit(1)
