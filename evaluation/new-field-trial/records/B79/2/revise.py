"""Recompute both phases, verify the carried answer, and publish the revision."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

from checks import integer_habitat, verify_network
from solve import habitat_metrics, habitat_trace, hydraulic_experiment, load


def occupancy(data, corrected):
    traces = {}
    for key, labels in data['plans'].items():
        calendar = labels[-1:] + labels[:-1] if corrected else labels
        assert Counter(calendar) == Counter(labels)
        trace = habitat_trace(data, calendar)
        # Index into the original calendar directly in the independent trace.
        indexed = [labels[(i - corrected) % len(labels)]
                   for i in range(data['steps'])]
        assert trace == integer_habitat(data, indexed)
        traces[key] = trace
    metrics = {key: habitat_metrics(trace) for key, trace in traces.items()}
    feasible = sorted((key for key in metrics if metrics[key][1] <= F(985, 1000)),
                      key=lambda key: (-metrics[key][0], key))
    return traces, metrics, feasible


def hydraulics(data):
    cases = {key: hydraulic_experiment(data, proposal)
             for key, proposal in data['proposals'].items()}
    for key, (_, pressures, _) in cases.items():
        verify_network(data, data['proposals'][key], pressures)
    scores = {key: result[0] for key, result in cases.items()}
    ranking = sorted(scores, key=lambda key: (scores[key], key))
    return cases, scores, ranking


def answer(hm, hr, qs, qr):
    return dict(habitat={key: list(map(str, val)) for key, val in hm.items()},
                hydraulic={key: str(val) for key, val in qs.items()},
                habitat_best=next(iter(hr), None), hydraulic_best=next(iter(qr), None))


def main():
    h, q = load('habitat.json'), load('hydraulic.json')
    old_ht, old_hm, old_hr = occupancy(h, False)
    ht, hm, hr = occupancy(h, True)
    old_qc, old_qs, old_qr = hydraulics(q)
    corrected = q | {'conductance': q['conductance'] | {'AD': F(q['conductance']['AD'], 2)}}
    qc, qs, qr = hydraulics(corrected)
    baseline = answer(old_hm, old_hr, old_qs, old_qr)
    assert baseline == load('phase1-answer.json')
    revised = answer(hm, hr, qs, qr)
    overrides = [k for k, edits in q['proposals'].items() if 'AD' in edits]
    for k in overrides:
        edits = q['proposals'][k]
        assert q['conductance'] | edits == corrected['conductance'] | edits
        assert old_qc[k] == qc[k]
    revised.update(
        habitat_winner_unchanged=revised['habitat_best'] == baseline['habitat_best'],
        hydraulic_ad_scores_unchanged=all(old_qs[k] == qs[k] for k in overrides),
        hydraulic_ad_ranks_unchanged=all(old_qr.index(k) == qr.index(k) for k in overrides),
    )
    Path('answer.json').write_text(json.dumps(revised, indent=2) + '\n')

    for key in hm:
        print(key, *(f'{float(x):.12f}' for x in (*old_hm[key], *hm[key])))
    print('Feasible order:', old_hr, '->', hr)
    for label in ('low', 'high'):
        print('Nursery at observation 1 under', label,
              f'{float(habitat_trace(h, [label])[1][1]):.12f}')
    a, b = old_hr[0], hr[0]
    for name, traces in [('original', old_ht), ('corrected', ht)]:
        differences = [x[1] - y[1] for x, y in zip(traces[b], traces[a])]
        print(name, b, 'minus', a, 'nursery diagnostic by observation',
              [round(float(value), 12) for value in differences[1:]])
        print('first observation / rest / total',
              *(f'{float(x):.12f}' for x in
                (differences[1], sum(differences[2:]), sum(differences[1:]))))
    print('Hydraulic order:', old_qr, '->', qr)
    for key in qc:
        print(key, 'ranks', old_qr.index(key) + 1, qr.index(key) + 1,
              'scores', *(f'{float(x):.12f}' for x in (old_qs[key], qs[key])),
              'drive 1 D', *(f'{float(c[key][1][0]["D"]):.12f}' for c in (old_qc, qc)))
        for name, c in [('original', old_qc), ('corrected', qc)]:
            print(' ', name, 'pressure/error per target',
                  [[(n, round(float(p[n]), 12), round(float(t[n]), 12)) for n in t]
                   for p, t in zip(c[key][1], c[key][2])])


if __name__ == '__main__':
    main()
