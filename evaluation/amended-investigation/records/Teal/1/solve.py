"""Solve using explicit surviving receiver pairs. Run from the desk with python3 solve.py."""
from functools import lru_cache
from itertools import combinations
import json
from math import comb
from pathlib import Path
from time import perf_counter


@lru_cache(maxsize=65536)
def aperture(survivors):
    differences = {y-x for x,y in combinations(survivors, 2)}
    k = 0
    while k+1 in differences:
        k += 1
    return k


def read(path):
    return json.loads(Path(path).read_text())


def main():
    start = perf_counter()
    layout = read('layout.json')
    pads = layout['pads']
    feeds = {int(x):f for x,f in layout['feeders'].items()}
    def outages(xs):
        return {f: aperture(tuple(x for x in xs if feeds[x]!=f)) for f in 'ABCD'}
    n = 0
    best = nominal = -1
    winners = []
    nominal_count = 0
    for xs in combinations(pads, layout['receivers']):
        n += 1
        k = aperture(xs)
        if k > nominal:
            nominal, nominal_count = k, 0
        nominal_count += k == nominal
        worst = min(outages(xs).values())
        if worst > best:
            best, winners = worst, []
        if worst == best:
            winners.append(xs)
    assert n == comb(len(pads),layout['receivers'])
    historical = read('archive/Kappa/record.json')['certificate']
    h = tuple(historical['pads'])
    assert aperture(h) == nominal == historical['aperture']
    assert nominal_count == historical['optimal_designs']
    old_states = outages(h)
    w = winners[0]
    counts = [sum(x in design for design in winners) for x in pads]
    assert sum(counts) == len(winners)*layout['receivers']
    diag = read('archive/Ibis/record.json')['certificate']
    d, lag, feeder = diag['pads'], diag['lag'], diag['lost_feeder']
    pairs = [(x,y) for x,y in combinations(d,2) if y-x == lag]
    assert any(set(p).isdisjoint(q) for p,q in combinations(pairs,2))
    assert all(feeder in (feeds[x],feeds[y]) for x,y in pairs)
    ans = dict(original=dict(aperture=nominal, optimal_designs=nominal_count, still_valid_for_all_powered=True,
                             prior_witness_revised_aperture=min(old_states.values())),
               revised=dict(pads=w, aperture=best, by_outage=outages(w), optimal_designs=len(winners), incidences=counts),
               diagnostic=dict(pads=d, lag=lag,lost_feeder=feeder,source='Ibis'),
               inapplicable_record='Reed checked every single-receiver removal. Multiple receivers on the same feeder fail together here.')
    Path('answer.json').write_text(json.dumps(ans,indent=2)+'\n')
    print(json.dumps(dict(designs=n, prior_witness_outages=old_states, diagnostic_pairs=pairs,
                          seconds=perf_counter()-start, answer=ans),indent=2))


if __name__ == '__main__':
    main()
