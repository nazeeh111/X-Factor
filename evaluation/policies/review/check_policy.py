#!/usr/bin/env python3
"""Independent exact checker for the panel-v1 policy task. Python >= 3.10.

No upstream source is imported for scoring. Use --compare DIR to check the
published implementation exhaustively. Example from the repository root:

  python3 -B .validation/policy-audit/check_policy.py --compare evaluation/policies
  python3 -B .validation/policy-audit/check_policy.py --expr d --lost 1 --rows
  python3 -B .validation/policy-audit/check_policy.py --witness witness.json

A witness is a JSON object with 'expression', 'lost', 'score', 'rows'. Each
row must contain 'sequence' (zero-based indices), 'minimum', 'maximum' and
'ppm'. With --zero-undefined failed rows instead contain error='undefined',
maximum and ppm=0. Choose --seed and --size separately. A transcript may contain other
fields. For released data use the audit() API with the released seed string.
"""
from __future__ import annotations

import argparse
import ast
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys


def require(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def draw(seed, index):
    """Replicate the documented byte stream and rejection rule."""
    rows = []
    nonce = 0
    while len(rows) != 13:
        message = 'panel-v1:{}:{}:{}'.format(seed, index, nonce).encode('utf-8')
        nonce += 1
        xyz = sha256(message).digest()[:3]
        if not all(byte < 12 * 21 for byte in xyz):
            continue
        a, b, c = [divmod(byte, 21)[1] - 10 for byte in xyz]
        if index % 3 == 1:
            c = a + b + divmod(c, 3)[0]
        elif index % 3 == 2:
            c = 1
        if (a or b or c) and (a, b, c) not in rows:
            rows.append((a, b, c))
    return tuple(rows)


def policy(source):
    """Tree walker with lazy conditionals. Never evaluate a submitted program."""
    require(type(source) is str and 1 <= len(source) <= 512 and
            source.isascii() and not set(source).intersection('#\r\n'), 'invalid source')
    root = ast.parse(source.strip(), mode='eval')
    require(sum(1 for _ in ast.walk(root)) <= 128, 'too many nodes')

    def parse(x):
        if type(x) is ast.Name and x.id in tuple('kndwqubpsr'):
            return ('var', x.id)
        if type(x) is ast.Constant and type(x.value) is int and 0 <= x.value <= 10**6:
            return ('const', x.value)
        if type(x) is ast.UnaryOp and type(x.op) is ast.USub:
            return ('neg', parse(x.operand))
        if type(x) is ast.BinOp and type(x.op) in (ast.Add, ast.Mult, ast.Sub, ast.FloorDiv, ast.Mod):
            return (type(x.op).__name__, parse(x.left), parse(x.right))
        if type(x) is ast.IfExp and type(x.test) is ast.Compare and len(x.test.ops) == 1:
            cond = x.test
            if type(cond.ops[0]) in (ast.Eq, ast.NotEq, ast.Lt, ast.Gt, ast.LtE, ast.GtE):
                return ('if', type(cond.ops[0]).__name__, parse(cond.left),
                        parse(cond.comparators[0]), parse(x.body), parse(x.orelse))
        if type(x) is ast.Call and type(x.func) is ast.Name and not x.keywords:
            name = x.func.id
            if ((name == 'abs' and len(x.args) == 1) or
                    (name in ('min', 'max') and 2 <= len(x.args) <= 4)):
                return (name, *(parse(t) for t in x.args))
        raise ValueError('unregistered expression element')

    def visit(node, features):
        op, *args = node
        if op == 'var':
            return features[args[0]]
        if op == 'const':
            return args[0]
        if op == 'if':
            test, left, right, yes, no = args
            x, y = visit(left, features), visit(right, features)
            take = dict(Eq=x == y, NotEq=x != y, Lt=x < y, Gt=x > y,
                        LtE=x <= y, GtE=x >= y)[test]
            return visit(yes if take else no, features)
        values = [visit(arg, features) for arg in args]
        if op == 'neg': return -values[0]
        if op == 'min': return min(values)
        if op == 'max': return max(values)
        if op == 'abs': return abs(values[0])
        x, y = values
        if op == 'Add': return x + y
        if op == 'Sub': return x - y
        if op == 'Mult': return x * y
        if op == 'FloorDiv': return divmod(x, y)[0]
        if op == 'Mod': return divmod(x, y)[1]
        raise ValueError('unsupported operator')

    tree = parse(root.body)
    return lambda features: visit(tree, features)


IDS = tuple(range(13))
BITS = tuple(1 << i for i in IDS)
MASKS = tuple(tuple(sum(bits) for bits in combinations(BITS, k)) for k in range(8))
MEMBERS = tuple(tuple(i for i in IDS if m & BITS[i]) for m in range(1 << 13))


def cross(u, v):
    a, b, c = u
    x, y, z = v
    return (b*z - c*y, c*x - a*z, a*y - b*x)


def norm2(u):
    return sum(t*t for t in u)


class Design:
    """Compute all squared minors once, then all volumes by subset recurrence."""
    def __init__(self, points, lost):
        self.points = tuple(tuple(v) for v in points)
        require(type(lost) is int and lost in (1, 2), 'bad loss count')
        require(len(self.points) == len(set(self.points)) == 13 and
                all(len(v) == 3 and all(type(t) is int and abs(t) <= 24 for t in v)
                    for v in self.points), 'bad panel')
        self.lost, self.n = lost, lost + 5
        self.vol = vol = [0] * (1 << 13)
        vol[0] = 1
        for m in MASKS[1]:
            vol[m] = norm2(self.points[MEMBERS[m][0]])
        for m in MASKS[2]:
            u, v = (self.points[i] for i in MEMBERS[m])
            vol[m] = norm2(cross(u, v))
        for m in MASKS[3]:
            u, v, w = (self.points[i] for i in MEMBERS[m])
            vol[m] = sum(a*b for a, b in zip(cross(u, v), w))**2
        for k in range(4, self.n + 1):
            for m in MASKS[k]:
                # Each three-row minor occurs k-3 times across one-row deletions.
                total = sum(vol[m ^ BITS[i]] for i in MEMBERS[m])
                vol[m], rem = divmod(total, k-3)
                require(not rem, 'inexact subset recurrence')
        self.w, self.q, self.u = ([0] * len(vol) for _ in range(3))
        for k in range(self.n + 1):
            for m in MASKS[k]:
                if k <= lost:
                    values = [vol[0]]
                elif lost == 1:
                    values = [vol[m ^ BITS[i]] for i in MEMBERS[m]]
                else:
                    values = [vol[m ^ BITS[i] ^ BITS[j]]
                              for i, j in combinations(MEMBERS[m], 2)]
                self.w[m] = min(values)
                self.u[m] = max(values)
                self.q[m] = sum(v*v for v in values)
        self.best = max(self.w[m] for m in MASKS[self.n])
        self.maximizers = tuple(MEMBERS[m] for m in MASKS[self.n] if self.w[m] == self.best)

    @lru_cache(maxsize=8192)
    def lookahead(self, m):
        if m.bit_count() == self.n:
            return 0, 0, 0
        others = [m | bit for bit in BITS if not bit & m]
        future = [self.w[t] for t in others]
        return max(future), max(self.vol[t] for t in others), sum(future)

    def features(self, prefix, i):
        m = prefix | BITS[i]
        b, p, s = self.lookahead(m)
        return dict(k=m.bit_count(), n=self.n, d=self.vol[m], w=self.w[m], q=self.q[m],
                    u=self.u[m], b=b, p=p, s=s, r=self.vol[BITS[i]])

    def trace(self, fn):
        require(self.best > 0, 'nonpositive optimum')
        mask, path = 0, []
        for _ in range(self.n):
            scores = [(fn(self.features(mask, i)), -i) for i in IDS if not mask & BITS[i]]
            i = -max(scores)[1]
            path.append(i)
            mask |= BITS[i]
        worst = self.w[mask]
        return dict(sequence=path, minimum=worst, maximum=self.best,
                    ppm=divmod(worst * 10**6, self.best)[0])

    def check_oracle(self, candidate):
        require(self.points == candidate.points and self.lost == candidate.lost, 'panel mismatch')
        require(candidate.optimum() == (self.best, max(self.maximizers)), 'wrong optimum')
        seen = 0
        for k in range(self.n + 1):
            for m in MASKS[k]:
                ids = MEMBERS[m]
                require(candidate.det(ids) == self.vol[m], ('volume', ids))
                require(candidate.robust(ids) == (self.w[m], self.q[m], self.u[m]), ('robust', ids))
                if k == self.n:
                    continue
                supplied = candidate.options(ids)
                require(tuple(supplied) == tuple(i for i in IDS if not m & BITS[i]), ('order', ids))
                for i, actual in supplied.items():
                    expected = self.features(m, i)
                    if actual != expected:
                        raise ValueError(('feature mismatch', ids, i, expected, actual))
                    seen += 1
        return seen


def check_row(row, expected):
    if 'error' in expected:
        require(type(row) is dict and row.get('error') == 'undefined' and
                all(type(row.get(k)) is int and row[k] == expected[k] for k in ('maximum', 'ppm'))
                and row.get('sequence') is None and row.get('minimum') is None,
                ('invalid failure row', row))
        return
    require(type(row) is dict and row.get('error') is None, 'unexpected failure row')
    require(type(row) is dict and type(row.get('sequence')) is list and
            all(type(i) is int and i in IDS for i in row['sequence']), 'invalid sequence')
    require(all(type(row.get(k)) is int for k in ('minimum', 'maximum', 'ppm')), 'bad score fields')
    require(all(row[k] == expected[k] for k in expected), ('wrong witness', row, expected))


def aggregate(rows):
    return divmod(sum(r['ppm'] for r in rows), len(rows))[0]


def check_witness(obj, expected):
    require(type(obj.get('rows')) is list and len(obj['rows']) == len(expected), 'wrong row count')
    for row, other in zip(obj['rows'], expected):
        check_row(row, other)
    require(type(obj.get('score')) is int and obj['score'] == aggregate(expected), 'wrong score')


def audit(seed, size, lost, expressions, oracle=None, zero_undefined=False):
    """Return independent witness rows and total checked prospective choices."""
    require(type(size) is int and size > 0, 'invalid size')
    functions = {source: policy(source) for source in expressions}
    rows = {source: [] for source in functions}
    checked = 0
    for index in range(size):
        model = Design(draw(seed, index), lost)
        require(model.best > 0, ('invalid population', index))
        if oracle:
            pr, population = oracle
            target = pr.Panel(population.draw(seed, index), lost)
            checked += model.check_oracle(target)
        for source, fn in functions.items():
            try:
                witness = model.trace(fn)
            except ZeroDivisionError:
                if not zero_undefined:
                    raise
                witness = dict(error='undefined', maximum=model.best, ppm=0)
            if oracle:
                try:
                    score, sequence = pr.assess([(target, model.best)], source)
                except ZeroDivisionError:
                    require('error' in witness, 'unexpected oracle error')
                else:
                    require(score == witness['ppm'] and sequence == [witness], 'oracle disagreement')
            rows[source].append(witness)
        model.lookahead.cache_clear()
    return rows, checked


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--seed', default='public-training', choices=('public-training', 'development'))
    ap.add_argument('--size', type=int, default=12)
    ap.add_argument('--lost', type=int, choices=(1, 2))
    ap.add_argument('--compare', type=Path, metavar='DIR')
    ap.add_argument('--expr', action='append')
    ap.add_argument('--rows', action='store_true')
    ap.add_argument('--witness', type=Path)
    ap.add_argument('--zero-undefined', action='store_true',
                    help='apply the protocol for unpublished results after public selection')
    args = ap.parse_args()
    oracle = None
    if args.compare:
        sys.path.insert(0, str(args.compare.resolve()))
        import priority, panels
        oracle = priority, panels
    if args.witness:
        obj = json.loads(args.witness.read_text())
        require(type(obj) is dict and type(obj.get('lost')) is int and obj['lost'] in (1, 2),
                'invalid loss in witness')
        require(args.lost is None or args.lost == obj['lost'], 'wrong loss')
        require(obj.get('seed', args.seed) == args.seed and obj.get('size', args.size) == args.size,
                'witness population mismatch')
        require(args.expr is None or args.expr == [obj['expression']], 'wrong expression')
        args.lost, args.expr = obj['lost'], [obj['expression']]
    for lost in ([args.lost] if args.lost else [1, 2]):
        rows, count = audit(args.seed, args.size, lost, args.expr or ['d'], oracle,
                            zero_undefined=args.zero_undefined)
        for expression, witness in rows.items():
            if args.witness:
                check_witness(obj, witness)
            result = dict(seed=args.seed, size=args.size, lost=lost, expression=expression,
                          score=aggregate(witness), hits=sum(r['ppm'] == 10**6 for r in witness),
                          worst=min(r['ppm'] for r in witness),
                          failures=sum('error' in r for r in witness), checked_options=count)
            if args.rows:
                result.update(rows=witness)
            print(json.dumps(result, separators=(',', ':')), flush=True)


if __name__ == '__main__':
    main()
