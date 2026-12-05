from fractions import Fraction as F
import json
from pathlib import Path


def load(name):
    return json.loads(Path(name).read_text(), parse_float=F)


def habitat_trace(data, calendar):
    kernels = {
        label: [[F(w, sum(row)) for w in row] for row in rows]
        for label, rows in data['kernels'].items()
    }
    p = [F(w, sum(data['initial'])) for w in data['initial']]
    trace = [p]
    for i in range(data['steps']):
        k = kernels[calendar[i % len(calendar)]]
        p = [sum(p[u] * k[u][v] for u in range(4)) for v in range(4)]
        trace.append(p)
    return trace


def habitat_metrics(trace):
    return sum(row[1] for row in trace[1:]), trace[-1][3]


def elimination(rows):
    rows = [list(map(F, row)) for row in rows]
    for i in range(len(rows)):
        pivot = next(j for j in range(i, len(rows)) if rows[j][i])
        rows[i], rows[pivot] = rows[pivot], rows[i]
        weight = rows[i][i]
        rows[i] = [entry / weight for entry in rows[i]]
        for j, row in enumerate(rows):
            if j != i and row[i]:
                rows[j] = [a - row[i] * b for a, b in zip(row, rows[i])]
    return [row[-1] for row in rows]


def network_pressure(nodes, edges, boundary):
    interior = [node for node in nodes if node not in boundary]
    index = {node: i for i, node in enumerate(interior)}
    rows = [[0] * (len(interior) + 1) for _ in interior]
    for (u, v), conductance in edges.items():
        for a, b in ((u, v), (v, u)):
            if a in index:
                row = rows[index[a]]
                row[index[a]] += conductance
                if b in index:
                    row[index[b]] -= conductance
                else:
                    row[-1] += conductance * boundary[b]
    return boundary | dict(zip(interior, elimination(rows)))


def hydraulic_experiment(data, proposal):
    edges = data['conductance'] | proposal
    scores, pressures = [], []
    for drive in data['drives']:
        pressure = network_pressure(data['nodes'], edges, drive['boundary'])
        pressures.append(pressure)
        scores.append({node: (pressure[node] - target) ** 2
                       for node, target in drive['target'].items()})
    return sum(sum(score.values()) for score in scores), pressures, scores


def main():
    h = load('habitat.json')
    q = load('hydraulic.json')
    hm = {key: habitat_metrics(habitat_trace(h, calendar))
          for key, calendar in h['plans'].items()}
    qm = {key: hydraulic_experiment(q, proposal)[0]
          for key, proposal in q['proposals'].items()}
    feasible = [key for key in hm if hm[key][1] <= F(985, 1000)]
    results = dict(
        habitat={key: list(map(str, vals)) for key, vals in hm.items()},
        hydraulic={key: str(val) for key, val in qm.items()},
        habitat_best=min(feasible, key=lambda key: (-hm[key][0], key), default=None),
        hydraulic_best=min(qm, key=lambda key: (qm[key], key), default=None),
    )
    Path('answer.json').write_text(json.dumps(results, indent=2) + '\n')
    for key, vals in hm.items():
        print(key, *map(float, vals), key in feasible)
    for key in sorted(qm, key=lambda key: (qm[key], key)):
        print(key, float(qm[key]))
    print(results['habitat_best'], results['hydraulic_best'])


if __name__ == '__main__':
    main()
