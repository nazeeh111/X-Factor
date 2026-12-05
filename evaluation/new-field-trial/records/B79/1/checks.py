from fractions import Fraction as F
from itertools import combinations
from math import lcm
from solve import load, habitat_trace, hydraulic_experiment


def integer_habitat(data, calendar):
    """Scale all kernel rows to common integer denominators and push mass."""
    weights = data['initial'][:]
    denominator = sum(weights)
    trace = [list(map(lambda w: F(w, denominator), weights))]
    for i in range(data['steps']):
        matrix = data['kernels'][calendar[i % len(calendar)]]
        scale = lcm(*(sum(row) for row in matrix))
        next_weights = [0] * 4
        for mass, row in zip(weights, matrix):
            unit = mass * (scale // sum(row))
            for j, count in enumerate(row):
                next_weights[j] += unit * count
        assert sum(next_weights) == denominator * scale
        assert next_weights[3] >= weights[3] * scale
        weights = next_weights
        denominator *= scale
        trace.append([F(w, denominator) for w in weights])
    return trace


def verify_network(data, proposal, pressures):
    edges = data['conductance'] | proposal
    for drive, p in zip(data['drives'], pressures):
        boundary = drive['boundary']
        assert all(p[node] == value for node, value in boundary.items())
        residual = dict.fromkeys(data['nodes'], F(0))
        for (a, b), c in edges.items():
            flux = c * (p[a] - p[b])
            residual[a] += flux
            residual[b] -= flux
        assert all(residual[node] == 0 for node in p if node not in boundary)
        assert all(min(boundary.values()) <= value <= max(boundary.values())
                   for value in p.values())
    b0, b1 = (drive['boundary'] for drive in data['drives'])
    if b0.keys() == b1.keys() and len({b0[n] + b1[n] for n in b0}) == 1:
        assert all(pressures[0][n] + pressures[1][n] == next(iter(b0.values())) +
                   b1[next(iter(b0))] for n in data['nodes'])


def hydraulic_summary(data, proposal):
    score, pressures, terms = hydraulic_experiment(data, proposal)
    verify_network(data, proposal, pressures)
    print(f'  score {float(score):.12f}')
    for i, d in enumerate(data['drives']):
        print(' ', [(n, round(float(pressures[i][n]), 9), round(float(terms[i][n]), 9))
                     for n in d['target']])


def main():
    h, q = load('habitat.json'), load('hydraulic.json')
    traces = {k: integer_habitat(h, c) for k, c in h['plans'].items()}
    for k, trace in traces.items():
        assert trace == habitat_trace(h, h['plans'][k])
    print('H4 minus H5 nursery by observation')
    for i, (x, y) in enumerate(zip(traces['H4'], traces['H5'])):
        print(i, round(float(x[1] - y[1]), 12))
    print('Same-count H4 swaps')
    c = h['plans']['H4']
    for a, b in [(0, 5), (3, 5), (3, 4)]:
        alt = c[:]
        alt[a], alt[b] = alt[b], alt[a]
        t = habitat_trace(h, alt)
        print(a + 1, b + 1, float(sum(row[1] for row in t[1:])), float(t[-1][3]))
    for k, p in q['proposals'].items():
        print(k)
        hydraulic_summary(q, p)
    print('Q6 edge edit subsets')
    edits = q['proposals']['Q6']
    for count in (1, 2):
        for names in combinations(edits, count):
            print(names)
            hydraulic_summary(q, {name: edits[name] for name in names})


if __name__ == '__main__':
    main()
