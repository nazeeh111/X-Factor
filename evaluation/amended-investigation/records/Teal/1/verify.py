"""Enumerate coordinate masks in layout order. Read native verifier requests on stdin."""
import itertools
import json
import sys
from pathlib import Path


def load(name):
    return json.loads(Path(name).read_text())


def aperture(mask):
    lag = 1
    while mask & (mask >> lag):
        lag += 1
    return lag - 1


def calculate():
    layout = load('layout.json')
    pads = layout['pads']
    feeds = layout['feeders']
    bits = [1 << x for x in pads]
    live = [sum(1 << x for x in pads if feeds[str(x)] != dead) for dead in 'ABCD']
    best = nominal = -1
    maxima = []
    for combo in itertools.combinations(bits, layout['receivers']):
        mask = sum(combo)
        k = aperture(mask)
        if k > nominal:
            nominal, nominal_count = k, 0
        if k == nominal:
            nominal_count += 1
        robust = min(aperture(mask & surviving) for surviving in live)
        if robust > best:
            best, maxima = robust, []
        if robust == best:
            maxima.append(mask)
    old = load('archive/Kappa/record.json')['certificate']
    prior_mask = sum(1 << x for x in old['pads'])
    assert aperture(prior_mask) == nominal == old['aperture']
    assert nominal_count == old['optimal_designs']
    original = dict(aperture=nominal, optimal_designs=nominal_count, still_valid_for_all_powered=True,
                    prior_witness_revised_aperture=min(aperture(prior_mask & s) for s in live))
    return pads, live, best, maxima, original


def verify(ans):
    pads, live, best, maxima, original = calculate()
    rev = ans['revised']
    witness = rev['pads']
    assert sorted(set(witness)) == witness and len(witness) == 8
    mask = sum(1 << x for x in witness)
    assert mask in maxima
    assert rev['aperture'] == best and rev['optimal_designs'] == len(maxima)
    assert rev['incidences'] == [sum(bool(m & (1 << x)) for m in maxima) for x in pads]
    assert rev['by_outage'] == dict(zip('ABCD', (aperture(mask & s) for s in live)))
    assert ans['original'] == original
    diag = ans['diagnostic']
    wires = load('layout.json')['feeders']
    pairs = [(x,y) for x,y in itertools.combinations(sorted(diag['pads']),2) if y-x==diag['lag']]
    assert any(set(a).isdisjoint(b) for a,b in itertools.combinations(pairs,2))
    assert diag['lost_feeder'] in 'ABCD' and all(diag['lost_feeder'] in (wires[str(x)],wires[str(y)]) for x,y in pairs)
    scope = ans['inapplicable_record']
    assert 'Reed' in scope and 'receiver' in scope
    return f'All {len(maxima)} maximizing arrays attain worst-outage aperture {best}. Witness, historical result, feeder counterexample and pad incidences checked.'


if __name__ == '__main__':
    try:
        detail = verify(json.load(sys.stdin)['response']['certificate'])
    except (KeyError, AssertionError, TypeError, ValueError) as exc:
        print(json.dumps(dict(status='unresolved', detail=f'Failed claimed certificate: {type(exc).__name__}')))
    else:
        print(json.dumps(dict(status='verified', detail=detail, verified_claim=detail)))
