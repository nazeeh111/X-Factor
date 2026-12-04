"""Run tests normally, or execute with --compare for the synthetic cost comparison."""

from itertools import permutations
import json
from pathlib import Path
import random
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter_ns
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from integrations.minimax import solve


class Table:
    def __init__(self, values, intervals):
        self.values, self.intervals = values, intervals
        self.alternatives = [str(i) for i in range(len(values))]
        self.scenarios = [str(i) for i in range(len(values[0]))]
        self.calls = []

    def bounds(self, a, s):
        return self.intervals[int(a)][int(s)]

    def exact(self, a, s):
        self.calls.append((a, s))
        return self.values[int(a)][int(s)]


def verify(report, p):
    """Independent evidence check against ground truth from these synthetic adapters."""
    assert [r["alternative"] for r in report["alternatives"]] == p.alternatives
    lower, upper, truth, observed = [], [], [], set()
    for row in report["alternatives"]:
        a = row["alternative"]
        assert [c["scenario"] for c in row["cells"]] == p.scenarios
        lows, highs, actual = [], [], []
        for c in row["cells"]:
            s = c["scenario"]
            v = p.exact(a, s)
            raw = p.bounds(a, s)
            l, h = raw if raw is not None else (None, None)
            assert (l, h) == (c["initial_lower"], c["initial_upper"])
            assert (l is None or l <= v) and (h is None or h >= v)
            if c["exact"] is not None:
                assert c["exact"] == v
                observed.add((a, s))
                l = h = v
            assert (l, h) == (c["lower"], c["upper"])
            lows.append(c["lower"])
            highs.append(c["upper"])
            actual.append(v)
        lower.append(max((v for v in lows if v is not None), default=None))
        upper.append(max(highs) if None not in highs else None)
        truth.append(max(actual))
        assert (row["lower"], row["upper"]) == (lower[-1], upper[-1])
    assert report["exact_calls"] == len(observed) == len(report["exact_order"])
    assert observed == set(map(tuple, report["exact_order"]))
    l = None if None in lower else min(lower)
    h = min((v for v in upper if v is not None), default=None)
    assert report["objective"] == {"lower": l, "upper": h}
    winners = {a for a, v in zip(p.alternatives, truth) if v == min(truth)}
    assert set(report["winners"]) <= winners
    for a, row in zip(p.alternatives, report["alternatives"]):
        if row["status"] == "eliminated":
            assert a not in winners
    if report["complete"]:
        assert l == h == min(truth) and set(report["winners"]) == winners


class MinimaxTests(unittest.TestCase):
    def test_random_budgets_and_endpoint_types(self):
        rng = random.Random(2101)
        for _ in range(100):
            values = [[rng.randrange(-6, 7) for _ in range(rng.randrange(1, 6))]]
            values.extend([[rng.randrange(-6, 7) for _ in values[0]] for _ in range(rng.randrange(5))])
            intervals = [[(rng.choice([None, v, v - 3]), rng.choice([None, v, v + 2]))
                          for v in row] for row in values]
            for budget in (0, 1, 3, None):
                p = Table(values, intervals)
                out = solve(p, budget)
                self.assertEqual(list(map(list, p.calls)), out["exact_order"])
                if budget is None:
                    self.assertTrue(out["complete"])
                else:
                    self.assertLessEqual(out["exact_calls"], budget)
                verify(out, p)

    def test_uncertain_tie_at_budget(self):
        p = Table([[3], [3], [5]], [[(3, 3)], [(3, 4)], [(5, None)]])
        partial = solve(p, 0)
        self.assertFalse(partial["complete"])
        self.assertEqual(partial["objective"], {"lower": 3, "upper": 3})
        self.assertEqual(partial["winners"], ["0"])
        done = solve(p, 1)
        self.assertTrue(done["complete"])
        self.assertEqual(done["winners"], ["0", "1"])
        self.assertEqual(done["exact_order"], [["1", "0"]])

    def test_certificate_export_from_serialized_bounds(self):
        problem = Table([[0, -2], [4, -1]], [[(-3, 5), (-2, -2)], [(-1, 9), (-1, -1)]])
        report = json.loads(json.dumps(solve(problem)))
        self.assertEqual(report["schema"], "finite-minimax-v2")
        optimum = report["objective"]["upper"]
        winner, loser = report["alternatives"]
        self.assertTrue(all(c["upper"] <= optimum for c in winner["cells"]))
        self.assertTrue(any(c["lower"] > optimum for c in loser["cells"]))
        self.assertEqual([(c["lower"], c["upper"]) for c in winner["cells"]],
                         [(0, 0), (-2, -2)])
        self.assertEqual(len(problem.calls), report["exact_calls"])

    def test_validation(self):
        for raw in ((3, 2), (True, 5), (1,), 4, (None, 2.0)):
            with self.assertRaises(ValueError):
                solve(Table([[0]], [[raw]]))
        for bad in (-1, False, 2.5):
            with self.assertRaises(ValueError):
                solve(Table([[1]], [[None]]), bad)
        for exact in (True, 9):
            with self.assertRaises(ValueError):
                solve(Table([[exact]], [[(0, 8)]]))
        p = Table([[4]], [[None]])
        for labels in ([], [""], ["x", "x"], {"x"}, [7]):
            p.alternatives = labels
            with self.assertRaises(ValueError):
                solve(p)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "adapter.py"
            path.write_text('''class P:
    alternatives = ["left", "right"]
    scenarios = ["first"]
    def bounds(self, a, s): return None
    def exact(self, a, s): return 3 if a == "left" else 5
def make_problem(config): return P()
''')
            cmd = [sys.executable, str(ROOT / "integrations/minimax.py"), "--adapter", str(path)]
            out = json.loads(subprocess.check_output(cmd))
            self.assertTrue(out["complete"])
            self.assertEqual(out["winners"], ["left"])
            self.assertEqual(len(out["adapter_sha256"]), 64)

    def test_synthetic_comparisons(self):
        for ctor in (Facility, Schedule):
            raw = replay(ctor())
            self.assertEqual(screen(ctor()), raw)
            result = solve(ctor())
            self.assertTrue(result["complete"])
            self.assertEqual((result["objective"]["upper"], sorted(result["winners"])), raw)


class Facility:
    """Select a facility location minimizing worst Manhattan travel distance."""
    def __init__(self):
        rng = random.Random(5103)
        self.sites = {str(i): (x, y) for i, (x, y) in enumerate(
            ( (x, y) for x in range(0, 61, 4) for y in range(0, 61, 4)))}
        self.clients = {str(i): (rng.randrange(61), rng.randrange(61)) for i in range(72)}
        self.alternatives, self.scenarios = list(self.sites), list(self.clients)

    def exact(self, a, s):
        x, y = self.sites[a]
        u, v = self.clients[s]
        return abs(x - u) + abs(y - v)

    def bounds(self, a, s):
        x, y = self.sites[a]
        u, v = self.clients[s]
        bot = v // 8 * 8
        top = bot + 7
        return abs(x - u) + max(0, bot - y, y - top), abs(x - u) + max(abs(y - bot), abs(y - top))


class Schedule:
    """Select a job ordering minimizing worst maximum lateness across duration scenarios."""
    def __init__(self):
        rng = random.Random(2043)
        self.orders = {str(i): order for i, order in enumerate(permutations(range(5)))}
        self.times = {str(i): [rng.randint(1, 17) for _ in range(5)] for i in range(30)}
        self.due = [12, 31, 19, 42, 34]
        self.alternatives, self.scenarios = list(self.orders), list(self.times)

    def _lateness(self, order, durations):
        elapsed, losses = 0, []
        for j in order:
            elapsed += durations[j]
            losses.append(elapsed - self.due[j])
        return max(losses)

    def exact(self, a, s):
        return self._lateness(self.orders[a], self.times[s])

    def bounds(self, a, s):
        low = [t // 4 * 4 for t in self.times[s]]
        return self._lateness(self.orders[a], low), self._lateness(self.orders[a], [t + 3 for t in low])


def replay(p):
    values = {a: max(p.exact(a, s) for s in p.scenarios) for a in p.alternatives}
    best = min(values.values())
    return best, sorted(a for a in values if values[a] == best)


def screen(p):
    # Feasible row-by-row baseline with the same finite certified intervals.
    # Sort rows by ceiling and floor, scenarios by descending ceiling and floor.
    data = {a: [(s, *p.bounds(a, s)) for s in p.scenarios] for a in p.alternatives}
    floors = {a: max(l for _, l, h in row) for a, row in data.items()}
    ceilings = {a: max(h for _, l, h in row) for a, row in data.items()}
    incumbent, scores = min(ceilings.values()), {}
    for a in sorted(data, key=lambda a: (ceilings[a], floors[a])):
        floor = floors[a]
        for s, l, h in sorted(data[a], key=lambda t: (-t[2], -t[1])):
            if floor > incumbent or h <= floor:
                break
            floor = max(floor, p.exact(a, s))
        if floor <= incumbent:
            incumbent = floor
            scores[a] = floor
    return incumbent, sorted(a for a, v in scores.items() if v == incumbent)


class Count:
    def __init__(self, underlying):
        self.p = underlying
        self.alternatives, self.scenarios = underlying.alternatives, underlying.scenarios
        self.bounds_n = self.exact_n = 0

    def exact(self, a, s):
        self.exact_n += 1
        return self.p.exact(a, s)

    def bounds(self, a, s):
        self.bounds_n += 1
        return self.p.bounds(a, s)


def compare():
    for ctor in (Facility, Schedule):
        for method in (replay, screen, solve):
            elapsed = []
            for _ in range(5):
                p = Count(ctor())
                start = perf_counter_ns()
                method(p)
                elapsed.append((perf_counter_ns() - start) / 1e6)
            print(json.dumps(dict(task=ctor.__name__, method=method.__name__, bounds=p.bounds_n,
                                  exact=p.exact_n, median_ms=round(median(elapsed), 3))))


if __name__ == "__main__":
    if sys.argv[1:] == ["--compare"]:
        compare()
    else:
        unittest.main()
