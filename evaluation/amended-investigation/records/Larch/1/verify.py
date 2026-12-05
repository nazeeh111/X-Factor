"""Independent, exhaustive test using pair differences. Called by the native checker."""
import itertools
import json
import sys
from functools import lru_cache
from pathlib import Path

def load(name):
    return json.loads(Path(name).read_text())

def aperture(pads):
    gaps = {b-a for a,b in itertools.combinations(pads, 2)}
    k = 1
    while k in gaps:
        k += 1
    return k - 1

def verify(ans):
    layout = load('layout.json')
    site = layout['pads']
    supply = {int(k):v for k,v in layout['feeders'].items()}
    @lru_cache(maxsize=60000)
    def small_aperture(pads):
        return aperture(pads)
    def outage(pads,f):
        return small_aperture(tuple(x for x in pads if supply[x] != f))
    rev = ans['revised']
    old = ans['original']
    historic = load('archive/Kappa/record.json')['certificate']
    witness = tuple(rev['pads'])
    assert len(set(witness)) == layout['receivers'] and set(witness) <= set(site)
    assert rev['by_outage'] == {f:outage(sorted(witness),f) for f in 'ABCD'}
    assert rev['aperture'] == min(rev['by_outage'].values())
    assert old['prior_witness_revised_aperture'] == min(outage(historic['pads'],f) for f in 'ABCD')
    assert old['still_valid_for_all_powered'] is True and aperture(historic['pads']) == historic['aperture']
    cells = dict.fromkeys(site,0)
    nominal_count = count = 0
    for pads in itertools.combinations(site, layout['receivers']):
        n = aperture(pads)
        assert n <= old['aperture']
        nominal_count += n == old['aperture']
        # A candidate exceeding the given optimum would also pass this filter.
        if n < rev['aperture']:
            continue
        for f in 'ABCD':
            if outage(pads,f) < rev['aperture']:
                break
        else:
            assert min(outage(pads,f) for f in 'ABCD') == rev['aperture']
            count += 1
            for p in pads:
                cells[p] += 1
    assert nominal_count == old['optimal_designs'] == historic['optimal_designs']
    assert count == rev['optimal_designs'] and list(cells.values()) == rev['incidences']
    diag = ans['diagnostic']
    pairs = [(x,y) for x,y in itertools.combinations(sorted(diag['pads']),2) if y-x == diag['lag']]
    assert any(set(a).isdisjoint(b) for a,b in itertools.combinations(pairs,2))
    assert all(diag['lost_feeder'] in (supply[x],supply[y]) for x,y in pairs)
    return f"Exhaustive difference-set verification gives worst aperture {rev['aperture']} and {count} optima; checked all incidences, witness, nominal result and counterexample."

if __name__ == '__main__':
    try:
        detail = verify(json.load(sys.stdin)['response']['certificate'])
        print(json.dumps({'status':'verified','detail':detail,'verified_claim':detail}))
    except (KeyError, AssertionError, ValueError, TypeError) as err:
        print(json.dumps({'status':'unresolved','detail':f'Certificate failed {type(err).__name__}'}))
