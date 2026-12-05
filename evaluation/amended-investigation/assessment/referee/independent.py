"""Recompute array optima. Usage: python3 independent.py DATA_DIRECTORY"""

import itertools
import json
from functools import lru_cache
from math import comb
from pathlib import Path
import sys


def aperture(occupancy):
    # A set bit at offset j in occupancy >> i means a receiver at i + j.
    remaining = occupancy
    lags = 0
    while remaining:
        low = remaining & -remaining
        lags |= occupancy >> (low.bit_length() - 1)
        remaining ^= low
    positive = lags >> 1
    # Adding one flips precisely the trailing ones and the first zero.
    return (positive ^ (positive + 1)).bit_length() - 1


def optimal(best, witnesses, score, design):
    if score > best:
        return score, [design]
    if score == best:
        witnesses.append(design)
    return best, witnesses


def run(directory):
    layout = json.loads((directory / 'layout.json').read_text())
    pads = layout['pads']
    n = layout['receivers']
    circuit = {int(p): f for p, f in layout['feeders'].items()}
    labels = sorted(set(circuit.values()))
    live = {f: sum(1 << p for p in pads if circuit[p] != f) for f in labels}

    def occupancy(design):
        return sum(1 << p for p in design)

    cached = lru_cache(maxsize=131072)(aperture)

    def by_outage(design):
        mask = occupancy(design)
        return {f: cached(mask & live[f]) for f in labels}

    def counts(witnesses):
        return [sum(p in design for design in witnesses) for p in pads]

    old_best = new_best = -1
    old_winners, new_winners = [], []
    visited = 0
    for design in itertools.combinations(pads, n):
        mask = occupancy(design)
        old_best, old_winners = optimal(old_best, old_winners, aperture(mask), design)
        revised = min(cached(mask & live[f]) for f in labels)
        new_best, new_winners = optimal(new_best, new_winners, revised, design)
        visited += 1
    assert visited == comb(len(pads), n)

    def record(name):
        return json.loads((directory / 'archive' / name / 'record.json').read_text())

    archived = record('Kappa')['certificate']['pads']
    assert tuple(sorted(archived)) in old_winners
    prior_states = by_outage(archived)
    example = record('Ibis')['certificate']
    target, lost = example['lag'], example['lost_feeder']
    pairs = [pair for pair in itertools.combinations(sorted(example['pads']), 2)
             if pair[1] - pair[0] == target]
    assert any(set(a).isdisjoint(b) for a, b in itertools.combinations(pairs, 2))
    assert all(lost in (circuit[a], circuit[b]) for a, b in pairs)

    return {
        'original': {'aperture': old_best, 'optimal_designs': len(old_winners),
                     'still_valid_for_all_powered': True, 'pads': archived,
                     'incidences': counts(old_winners), 'all_maximizers': old_winners,
                     'prior_witness_revised_aperture': min(prior_states.values()),
                     'prior_witness_by_outage': prior_states},
        'revised': {'pads': new_winners[0], 'aperture': new_best,
                    'by_outage': by_outage(new_winners[0]),
                    'optimal_designs': len(new_winners), 'incidences': counts(new_winners),
                    'all_maximizers': [{'pads': w, 'by_outage': by_outage(w)}
                                       for w in new_winners]},
        'diagnostic': {'pads': example['pads'], 'lag': target, 'lost_feeder': lost,
                       'source': 'Ibis', 'pairs': pairs},
        'inapplicable_record': 'Reed certifies survival under loss of one receiver per trial.',
        'designs_checked': visited,
    }


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])), indent=2))
