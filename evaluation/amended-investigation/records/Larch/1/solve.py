"""Run from desk root with python3 -B -S solve.py. Outputs the full certificate."""
import itertools
import json
import math
from pathlib import Path

def load(path):
    return json.loads(Path(path).read_text())

def score(mask):
    lag = 1
    while (mask >> lag) & mask:
        lag += 1
    return lag - 1

def main():
    layout = load('layout.json')
    site = layout['pads']
    stations = layout['receivers']
    feeders = {int(x): f for x,f in layout['feeders'].items()}
    survive = {f:sum(1<<x for x in site if feeders[x]!=f) for f in 'ABCD'}
    def outage_scores(mask):
        return {f:score(mask & keep) for f, keep in survive.items()}
    nominal = worst = -1
    nom_count = count = visited = 0
    witness = None
    for bits in itertools.combinations([1<<x for x in site],stations):
        visited += 1
        mask = sum(bits)
        n = score(mask)
        if n > nominal:
            nominal,nom_count = n,0
        if n == nominal:
            nom_count += 1
        for keep in survive.values():
            n = min(n,score(mask & keep))
            if n < worst:
                break
        else:
            if n > worst:
                worst,count = n,0
                incidence = dict.fromkeys(site,0)
                witness = [x for x in site if mask & (1<<x)]
            count += 1
            for x in site:
                incidence[x] += bool(mask & (1<<x))
    assert visited == math.comb(len(site),stations) and sum(incidence.values()) == stations*count
    prior = load('archive/Kappa/record.json')['certificate']
    oldmask = sum(1<<x for x in prior['pads'])
    assert (nominal,nom_count) == (prior['aperture'],prior['optimal_designs'])
    diagnostic = load('archive/Ibis/record.json')['certificate']
    xs,g,f = diagnostic['pads'],diagnostic['lag'],diagnostic['lost_feeder']
    pairs = [(a,b) for a,b in itertools.combinations(xs,2) if b-a == g]
    assert any(set(p).isdisjoint(q) for p,q in itertools.combinations(pairs,2))
    assert all(f in (feeders[a],feeders[b]) for a,b in pairs)
    return {'original':{'aperture':nominal,'optimal_designs':nom_count,'still_valid_for_all_powered':score(oldmask)==nominal,
                        'prior_witness_revised_aperture':min(outage_scores(oldmask).values())},
            'revised':{'pads':witness,'aperture':worst,'by_outage':outage_scores(sum(1<<x for x in witness)),
                       'optimal_designs':count,'incidences':list(incidence.values())},
            'diagnostic':{'pads':xs,'lag':g,'lost_feeder':f,'source':'Ibis'},
            'inapplicable_record':'Reed verifies deletion of any one receiver. A feeder can remove endpoints from both disjoint pairs simultaneously.'}

if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
