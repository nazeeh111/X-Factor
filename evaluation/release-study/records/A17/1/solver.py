"""Run from this desk with python3 -B -S solver.py."""
import itertools
import json
from math import comb, prod
from pathlib import Path


def load(name):
    return json.loads(Path(name).read_text())


def coverage():
    instance = load('array.json')
    groups, weights = instance['groups'], instance['condition_weights']
    masks = [[tuple(sum(1 << site for site in set(sites)) for sites in choice)
              for choice in group] for group in groups]
    # Each table maps the bits for a consecutive block of sites to their weight.
    tables = []
    for condition in weights:
        blocks = []
        for offset in range(0, len(condition), 16):
            values = [0]
            for weight in condition[offset:offset + 16]:
                values += [v + weight for v in values]
            blocks.append(values)
        tables.append(blocks)
    assert all(len(blocks) == 3 for blocks in tables)

    def half_designs(half):
        states = [(0, 0, 0)]
        for group in half:
            states = [(a | x, b | y, c | z)
                      for a, b, c in states for x, y, z in group]
        return states

    lhs, rhs = half_designs(masks[:4]), half_designs(masks[4:])
    (a0, a1, a2), (b0, b1, b2), (c0, c1, c2) = tables
    best, ties, winners = -1, 0, []
    for i, (a, b, c) in enumerate(lhs):
        for j, (x, y, z) in enumerate(rhs):
            u, v, w = a | x, b | y, c | z
            sa = a0[u & 65535] + a1[(u >> 16) & 65535] + a2[u >> 32]
            if sa < best:
                continue
            sb = b0[v & 65535] + b1[(v >> 16) & 65535] + b2[v >> 32]
            if sb < best:
                continue
            sc = c0[w & 65535] + c1[(w >> 16) & 65535] + c2[w >> 32]
            score = min(sa, sb, sc)
            if score > best:
                best, ties, winners = score, 0, []
            if score == best:
                ties += 1
                winners.append(i * len(rhs) + j)
    all_choices = itertools.product(*(range(len(g)) for g in groups))
    winner_ids = set(winners)
    examples = []
    for i, choice in enumerate(all_choices):
        if i in winner_ids:
            scores = [sum(weights[k][s] for s in set.union(*[
                set(groups[g][opt][k]) for g, opt in enumerate(choice)]))
                for k in range(3)]
            assert min(scores) == best
            examples.append((choice, scores))
    assert len(examples) == ties and len(lhs) * len(rhs) == prod(map(len, groups))
    return dict(choice=examples[0][0], guarantee=best, optimal_designs=ties), examples


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def calibration():
    instance, bulletin, prior = (load(name) for name in
        ('prior-data.json', 'service-bulletin.json', 'prior-receipt.json'))
    readings, total, response = instance['readings'], instance['total'], instance['response']
    rc = bulletin['reading_index_zero_based']
    new = bulletin['replacement_interval']
    original = readings[rc]['interval']
    def inside(value, bounds):
        return bounds[0] <= value <= bounds[1]
    def project(p):
        return [dot(p, row['coefficients']) for row in readings]
    def feasible(p):
        return (len(p) == len(response) and all(x >= 0 for x in p)
                and sum(p) == total and all(
                    inside(q, new if i == rc else readings[i]['interval'])
                    for i, q in enumerate(project(p))))
    def census_entry():
        return dict(count=0, minimum=None, maximum=None)
    old, new_result = census_entry(), census_entry()
    def record(target, p, value):
        target['count'] += 1
        for key, wit, better in [('minimum','min_witness',int.__lt__),
                                 ('maximum','max_witness',int.__gt__)]:
            if target[key] is None or better(value, target[key]):
                target[key], target[wit] = value, p
    dim = len(response)
    seen = 0
    for bars in itertools.combinations(range(total + dim - 1), dim-1):
        marks = (-1,) + bars + (total + dim - 1,)
        p = tuple(marks[i+1] - marks[i] - 1 for i in range(dim))
        seen += 1
        if any(not inside(dot(p, row['coefficients']), row['interval'])
               for i, row in enumerate(readings) if i != rc):
            continue
        q = dot(p, readings[rc]['coefficients'])
        value = dot(p, response)
        if inside(q, original):
            record(old, p, value)
        if inside(q, new):
            record(new_result, p, value)
    assert seen == comb(total + dim - 1, dim-1)
    assert all(old[k] == prior[k] for k in ('count','minimum','maximum'))
    for side in ('min','max'):
        p = prior[side + '_witness']
        new_result['old_' + side + '_feasible'] = feasible(p)
        witness = new_result[side + '_witness']
        assert feasible(witness) and dot(witness,response) == new_result[
            'minimum' if side == 'min' else 'maximum']
    details = {key:project(p) for key,p in [
        ('old minimum',prior['min_witness']),('old maximum',prior['max_witness']),
        ('new minimum',new_result['min_witness']),('new maximum',new_result['max_witness'])]}
    return new_result, details, seen


if __name__ == '__main__':
    arr, winners = coverage()
    cal, readings, population_count = calibration()
    result = dict(array=arr, calibration=cal)
    Path('answer.json').write_text(json.dumps(result, indent=2) + '\n')
    print(result, winners, readings, population_count, sep='\n')
