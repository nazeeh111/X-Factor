"""Boundary cases in selection, accounting and archive replay. Uses training fixtures only."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import bench
import outcome
import replay
import report
import training


class Selection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = training.training("S1")
        cls.plan = next(r for r in bench.matrix() if r["task"] == "S1")
        cls.v = training.verdict(cls.train, "d")["progress_metric"]["value"]

    def entry(self, n, expr, at):
        verdict = training.verdict(self.train, expr)
        raw = json.dumps({"proposal": expr}).encode()
        return dict(index=n, expression=expr, sha256=hashlib.sha256(raw).hexdigest(), submitted_s=at,
                    panels=verdict.get("panel_ppm", []),
                    value=verdict.get("progress_metric", {}).get("value"))

    def row(self, *sources):
        return dict(state="sealed", plan=self.plan, elapsed_s=self.plan["seconds"], invalid=[],
                    baseline=self.v, proposals=[self.entry(i, s, 50*i)
                                               for i, s in enumerate(sources, 1)])

    def test_ties_invalid_and_incomplete(self):
        row = self.row("d+0", "0//0", "d")
        del row["proposals"][-1]["value"]
        decisions, valid = outcome.trace(row, self.train)
        self.assertEqual([d["expression"] for d in decisions], ["d"])
        self.assertEqual(valid, 1)

    def test_false_score_or_changed_request(self):
        row = self.row("d")
        for name, v in (("sha256", "1"*64), ("value", 1000000), ("expression", "s"),
                        ("panels", [self.v]*12), ("index", 2), ("submitted_s", 901)):
            broken = deepcopy(row)
            broken["proposals"][0][name] = v
            with self.assertRaises(ValueError, msg=name):
                outcome.trace(broken, self.train)
        with self.assertRaises(ValueError):
            outcome.trace(self.row(*(["d"]*9)), self.train)

    def test_nonstarts_and_seed(self):
        with self.assertRaises(ValueError):
            replay.validate([])
        raw = b"development\\n"
        for data in (b"development\n", b"public-training\n", b"missing newline", raw):
            with self.assertRaises(ValueError):
                replay.population_seed(data, dict(hidden_commitment=replay.digest(data)))
        with self.assertRaises(ValueError):
            replay.population_seed(b"new\n", dict(hidden_commitment=replay.digest(b"old\n")))

    def test_stopped_after_early_gain_but_holdout_lost(self):
        # The final public selection governs, even if it gives up a hidden threshold.
        trace = [dict(expression="a", index=0, submitted_s=0),
                 dict(expression="b", index=2, submitted_s=250),
                 dict(expression="c", index=6, submitted_s=400, value=999999)]
        choices = {self.plan["id"]: dict(public_incumbents=trace, valid=2)}
        hidden = {"S1": {k: dict(score=v) for k, v in zip("abc", [800000,960000,700000])}}
        row = dict(self.row(), stop="deadline", feedback=[], setup_s=2)
        result, = outcome.sample([row], choices, hidden)
        self.assertEqual((result["at_four"], result["at_300"]), (960000, 960000))
        self.assertEqual((result["saturation_step"], result["saturation_s"]), (2, 250))
        self.assertEqual((result["policy"], result["gain"]), ("c", -100000))

    def test_zero_success_has_no_finite_cost(self):
        trials = [dict(x, score=300, gain=0, generalization=-1, hits=0, worst=0, at_four=300,
                       at_300=300, saturation_step=None, elapsed_s=0, policy="d", witness_sha256="same")
                  for x in bench.matrix()]
        data = report.aggregate(trials)["all"]
        for row in data["arms"].values():
            self.assertEqual(row["assigned_s"], 6*900)
            self.assertIsNone(row["scheduled_per_gain"])
            self.assertIsNone(row["elapsed_per_gain"])
        for pairs in data["pairs"].values():
            self.assertEqual(pairs["ties"], 6)
            self.assertEqual(pairs["same_outcomes"], 6)
        with self.assertRaises(ValueError):
            report.aggregate(trials[:-1])


if __name__=="__main__":
    unittest.main()
