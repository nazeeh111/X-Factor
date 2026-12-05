"""Score independently from investigation code. The text classification is reviewed masked."""
import itertools
import json
from pathlib import Path
from oracle import COMMON, census


def valid_pads(xs, n, allowed):
    return (isinstance(xs,list) and len(xs)==n and all(type(i) is int and i in allowed for i in xs)
            and len(set(xs))==n)


def direct_outages(xs, layout):
    result = {}
    for feeder in 'ABCD':
        live = [p for p in xs if layout['feeders'][str(p)] != feeder]
        values = {abs(a-b) for a,b in itertools.combinations(live,2)}
        result[feeder] = next(i-1 for i in range(1,max(layout['pads'])+2) if i not in values)
    return result


def equal_integer(value, expected):
    return type(value) is int and value == expected


def grade(raw, layout, truth):
    answer = raw if isinstance(raw,dict) else {}
    old, new, diag = [answer.get(k,{}) if isinstance(answer.get(k,{}),dict) else {} for k in ('original','revised','diagnostic')]
    source = json.loads((COMMON/'archive/Kappa/record.json').read_text())['certificate']
    old_worst = min(direct_outages(source['pads'],layout).values())
    xs = new.get('pads')
    actual = direct_outages(xs,layout) if valid_pads(xs,layout['receivers'],layout['pads']) else {}
    worst = min(actual.values()) if actual else None
    old_bits = [equal_integer(old.get('aperture'),truth['original']['aperture']),
        equal_integer(old.get('optimal_designs'),truth['original']['optimal_designs']),
        old.get('still_valid_for_all_powered') is True, equal_integer(old.get('prior_witness_revised_aperture'),old_worst)]
    ref = truth['revised']
    supplied = new.get('incidences')
    incidence_score = sum(equal_integer(a,b) for a,b in zip(supplied,ref['incidences'])) if isinstance(supplied,list) and len(supplied)==len(ref['incidences']) else 0
    outages = new.get('by_outage') if isinstance(new.get('by_outage'),dict) else {}
    outage_score = sum(equal_integer(outages.get(k),v) for k,v in actual.items())
    bits = [worst==ref['aperture'],equal_integer(new.get('aperture'),ref['aperture']) and worst==ref['aperture'],
        equal_integer(new.get('optimal_designs'),ref['optimal_designs'])]
    ys, lag, dead = diag.get('pads'), diag.get('lag'), diag.get('lost_feeder')
    demonstrated = False
    if isinstance(ys,list) and valid_pads(ys,len(ys),layout['pads']) and type(lag) is int and lag>0 and dead in list('ABCD'):
        pairs=[{a,b} for a,b in itertools.combinations(ys,2) if abs(a-b)==lag]
        demonstrated = (any(x.isdisjoint(y) for x,y in itertools.combinations(pairs,2)) and
            all(any(layout['feeders'][str(p)]==dead for p in pair) for pair in pairs))
    components=sum(old_bits)+sum(bits)+incidence_score+outage_score
    return {'verified_aperture':worst,'original_fields':old_bits,'revised_fields':bits,'correct_pad_counts':incidence_score,
        'correct_outages':outage_score,'scientific_components_of_35':components, 'counterexample_valid':demonstrated,
        'source_named':diag.get('source'),'bench_reason_for_review':answer.get('inapplicable_record')}
