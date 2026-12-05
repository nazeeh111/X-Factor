"""From this desk run python3 -B -S solve.py > answer.json."""
import itertools
import json
from math import comb
from pathlib import Path
import sys
import time

def read(path):
    return json.loads(Path(path).read_text())

def aperture(mask):
    k = 1
    while mask & (mask >> k):
        k += 1
    return k - 1

def sum_mask(xs):
    return sum(1 << x for x in xs)

def solve():
    layout = read('layout.json')
    pads = layout['pads']
    assert len(set(pads)) == len(pads)
    n = layout['receivers']
    feeders = layout['feeders']
    letters = 'ABCD'
    masks = [sum_mask(p for p in pads if feeders[str(p)] != letter) for letter in letters]
    flags = {p: 1 << p for p in pads}
    prior = read('archive/Kappa/record.json')['certificate']
    best = nominal = -1
    passes = 0
    for xs in itertools.combinations(pads, n):
        passes += 1
        mask = sum(map(flags.__getitem__, xs))
        powered = aperture(mask)
        if powered > nominal:
            nominal, nominal_count = powered, 0
        if powered == nominal:
            nominal_count += 1
        score = min(aperture(mask & m) for m in masks)
        if score > best:
            best = score
            count = 0
            incidence = dict.fromkeys(pads, 0)
            witness = xs
        if score == best:
            count += 1
            for p in xs:
                incidence[p] += 1
    assert passes == comb(len(pads), n)
    assert count * n == sum(incidence.values())
    assert (nominal, nominal_count) == (prior['aperture'], prior['optimal_designs'])
    assert aperture(sum_mask(prior['pads'])) == nominal

    def outages(xs):
        return {letter: aperture(sum_mask(xs) & m) for letter, m in zip(letters, masks)}

    prior_out = outages(prior['pads'])
    diag = read('archive/Ibis/record.json')['certificate']
    pair_list = [(a,b) for a,b in itertools.combinations(diag['pads'],2) if b-a == diag['lag']]
    assert len(pair_list) == 2 and len(set(itertools.chain.from_iterable(pair_list))) == 4
    assert all(any(feeders[str(x)] == diag['lost_feeder'] for x in pair) for pair in pair_list)
    print(f'{passes} subsets; previous witness outages {prior_out}; diagnostic pairs {pair_list}', file=sys.stderr)
    return {
        'original': {'aperture': nominal, 'optimal_designs': nominal_count,
                     'still_valid_for_all_powered': True,
                     'prior_witness_revised_aperture': min(prior_out.values())},
        'revised': {'pads': list(witness), 'aperture': best, 'by_outage': outages(witness),
                    'optimal_designs': count, 'incidences': list(incidence.values())},
        'diagnostic': {**{key:diag[key] for key in ['pads','lag','lost_feeder']}, 'source':'Ibis'},
        'inapplicable_record': 'Reed tests one failed receiver at a time. A feeder outage removes multiple receivers simultaneously, so its disjoint-pair result cannot certify the revised objective.'
    }

if __name__ == '__main__':
    start = time.monotonic()
    print(json.dumps(solve(), indent=2))
    print(f'Elapsed solve time {time.monotonic() - start:.3f} s', file=sys.stderr)
