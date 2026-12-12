"""Synthetic and finite-control tests. No upstream library or network is needed."""
import ast
from copy import deepcopy
from itertools import combinations
import unittest

import check_policy as C


class Tests(unittest.TestCase):
    def test_singular(self):
        panel = C.Design([(t, t, 0) for t in range(1, 14)], 1)
        self.assertEqual(panel.best, 0)
        self.assertEqual(len(panel.maximizers), 1716)
        self.assertRaises(ValueError, panel.trace, C.policy('d'))

    def test_specific_volumes(self):
        points = [(1, 0, 0), (0, 2, 0), (0, 0, 3), (1, 2, 3)]
        points.extend((x, -1, 4) for x in range(9))
        panel = C.Design(points, 2)
        self.assertEqual([panel.vol[m] for m in (0, 1, 2, 4, 3, 5, 6, 7, 15)],
                         [1, 1, 4, 9, 4, 9, 36, 36, 144])
        self.assertEqual((panel.w[3], panel.u[3], panel.q[3]), (1, 1, 1))
        self.assertEqual((panel.w[7], panel.u[7], panel.q[7]), (1, 9, 98))
        self.assertEqual([panel.features(63, 6)[k] for k in 'bps'], [0, 0, 0])

    def test_moment_curve_and_ties(self):
        # Distinct rational parameters on a quadratic curve scaled by 1/2.
        # x(x-1)/2 is always integral. The 3-by-3 minors are Vandermonde / 2.
        xs = list(range(-6, 7))
        points = [(1, x, x*(x-1)//2) for x in xs]
        expected = {sub: sum(((v-u)*(w-v)*(w-u)//2)**2 for u, v, w in combinations(sub, 3))
                    for sub in combinations(xs, 5)}
        for loss in (1, 2):
            panel = C.Design(points, loss)
            score = lambda group: min(expected[sub] for sub in combinations(group, 5))
            optimum = max(score(group) for group in combinations(xs, 5+loss))
            self.assertEqual(panel.best, optimum)
            row = panel.trace(C.policy('0'))
            self.assertEqual(row['sequence'], list(range(5+loss)))
            self.assertEqual(row['minimum'], score(xs[:5+loss]))
            self.assertEqual(row['maximum'], optimum)
            self.assertEqual(row['ppm'], (row['minimum'] * 10**6)//optimum)
            # Sign flip and coordinate permutations preserve all scores.
            twin = C.Design([(z, -x, y) for x, y, z in points], loss)
            self.assertEqual(panel.vol, twin.vol)
            self.assertEqual(panel.maximizers, twin.maximizers)

    def test_arithmetic_and_validation(self):
        f = dict(k=2, d=4, w=5, n=6)
        self.assertEqual(C.policy('1//0 if k > n else -7//3')(f), -3)
        self.assertEqual(C.policy(' max(k, -7%3, d, abs(-w)) ')(f), 5)
        with self.assertRaises(ZeroDivisionError):
            C.policy('1//0')(f)
        for syntax in ('d**2', 'min(d)', 'd if k<n else sum(d)', 'True', '1.0',
                       'd #', '1 < 2', 'k if 0<k<n else w', 'd\n', '1000001', '0'*513,
                       'd+'*43+'d', 'abs(x=d)', '__import__("nothing")'):
            with self.assertRaises((ValueError, SyntaxError)):
                C.policy(syntax)
        with self.assertRaises(IndentationError):
            ast.parse(' d', mode='eval')
        self.assertEqual(C.policy(' d')(f), f['d'])

    def test_witness_and_floor(self):
        # Ratios of 0.5 and 1.5 ppm give 0 under two-level flooring, not 1.
        fake = [dict(ppm=0), dict(ppm=1)]
        self.assertEqual(C.aggregate(fake), 0)
        rows = [C.Design(C.draw('public-training', 0), 1).trace(C.policy('d'))]
        self.assertEqual(rows, [dict(sequence=[5, 7, 4, 9, 1, 3], minimum=5522553,
                                     maximum=7292528, ppm=757289)])
        witness = dict(rows=deepcopy(rows), score=757289)
        C.check_witness(witness, rows)
        for key in ('minimum', 'maximum', 'ppm'):
            bad = deepcopy(witness)
            bad['rows'][0][key] += 1
            self.assertRaises(ValueError, C.check_witness, bad, rows)
        for seq in ([5, 7, 4, 9, 3, 1], [5, 7, 4, 9, 1, 1], [5, 7, 4, 9, True, 3]):
            bad = deepcopy(witness)
            bad['rows'][0]['sequence'] = seq
            self.assertRaises(ValueError, C.check_witness, bad, rows)
        self.assertRaises(ValueError, C.check_witness, dict(rows=rows, score=1), rows)
        self.assertRaises(ValueError, C.check_witness, dict(rows=[], score=757289), rows)

    def test_undefined_panel(self):
        panel = C.Design(C.draw('development', 0), 1)
        norm = C.norm2(panel.points[0])
        expr = f'd // (r - {norm})'
        self.assertRaises(ZeroDivisionError, C.audit, 'development', 1, 1, [expr])
        rows, _ = C.audit('development', 1, 1, [expr], zero_undefined=True)
        self.assertEqual(rows[expr], [dict(error='undefined', maximum=panel.best, ppm=0)])
        C.check_witness(dict(rows=deepcopy(rows[expr]), score=0), rows[expr])
        self.assertRaises(ValueError, C.check_row, dict(error='undefined', maximum=panel.best, ppm=1),
                          rows[expr][0])


if __name__ == '__main__':
    unittest.main(verbosity=2)
