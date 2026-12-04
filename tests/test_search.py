import unittest
from fractions import Fraction

from integrations.search import late_acceptance


class LateAcceptanceTests(unittest.TestCase):
    def test_worse_move_inside_history_reaches_better_basin(self):
        transitions = {10: 4, 4: 7, 7: 1, 1: 8}
        def run(length):
            return late_acceptance(10, lambda x, rng: transitions[x], int,
                                   evaluation_budget=5, seed=0, history_length=length)

        self.assertEqual(run(1).candidate, 4)
        self.assertEqual(run(3).candidate, 1)

    def test_invalid_and_mutating_proposals_spend_budget_and_preserve_best(self):
        steps = iter([2, -1, 8, 9])
        inputs, checked, events = [], [], []
        def move(state, rng):
            inputs.append(state[0])
            state[0] = next(steps)
            return state
        def cost(state):
            checked.append(state[0])
            if state[0] >= 0:
                return Fraction(state[0], 10**20)
        def report(best):
            events.append((best.evaluations, best.candidate[0]))
            best.candidate[0] = -1000

        initial = [10]
        result = late_acceptance(initial, move, cost, seed=2, evaluation_budget=5,
                                 on_improvement=report)
        self.assertEqual(initial, [10])
        self.assertEqual(inputs, [10, 2, 2, 8])
        self.assertEqual(checked, [10, 2, -1, 8, 9])
        self.assertEqual(events, [(1, 10), (2, 2)])
        self.assertEqual((result.candidate, result.cost, result.evaluations),
                         ([2], Fraction(2, 10**20), 5))

    def test_budget_one_and_seeded_replay(self):
        def fail_move(state, rng):
            self.fail("a budget of one permits only the initial evaluation")
        result = late_acceptance(2, fail_move, int, evaluation_budget=1, seed=0)
        self.assertEqual((result.candidate, result.evaluations), (2, 1))
        def run():
            trace = []
            def move(state, rng):
                trace.append(rng.randrange(-6, 7))
                return state + trace[-1]
            result = late_acceptance(100, move, int, evaluation_budget=16, seed=3)
            return result, trace
        self.assertEqual(run(), run())

    def test_bad_initial_or_parameters(self):
        for cost, exception in ((lambda x: None, ValueError), (float, TypeError), (bool, TypeError)):
            with self.subTest(cost=cost), self.assertRaises(exception):
                late_acceptance(0, None, cost, evaluation_budget=1, seed=0)
        for budget, length in ((0, 1), (2, 0), (1.5, 1), (True, 1)):
            with self.subTest(budget=budget, length=length), self.assertRaises(ValueError):
                late_acceptance(0, None, None, evaluation_budget=budget, history_length=length, seed=1)
