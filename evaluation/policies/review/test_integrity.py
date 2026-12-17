"""Reject the inventory, clock and selection counterexamples found by the second reviewer."""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import replay


def rows():
    return json.loads((HERE / "results" / "receipts.json").read_bytes())


class Archive(unittest.TestCase):
    def setUp(self):
        self.all = rows()
        self.modified = next(row for row in self.all if row["plan"]["id"] == "63a9600f1873")
        self.original = next(row for row in self.all if row["plan"]["id"] == "40527490debb")

    def reject(self, observed):
        with self.assertRaisesRegex(ValueError, observed):
            replay.validate(self.all)

    def test_archived(self):
        replay.validate(self.all)

    def test_swap_even_within_an_identical_question(self):
        target = self.modified["materials"]
        for key in list(target):
            if key.startswith("engine/"):
                del target[key]
        for key, value in self.original["materials"].items():
            if key.startswith("engine/"):
                target[key] = value
        self.reject("Runtime does not match")

    def test_changed_console_message(self):
        observed = self.all[0]["feedback"][0]
        observed["sha256"] = "b"*64
        with self.assertRaisesRegex(ValueError, "Wrong console message"):
            replay.integrity.console(HERE / "results", self.all)

    def test_answer_on_desk(self):
        self.all[4]["materials"]["answers.json"] = "0"*64
        self.reject("Unexpected participant materials")

    def test_reply_before_score(self):
        self.modified["proposals"][0]["evaluated_s"] = 1800
        self.reject("Evaluation outside")

    def test_missing_value_in_complete_ledger(self):
        del self.original["proposals"][-1]["value"]
        self.reject("Missing result")

    def test_skipped_call(self):
        self.modified["engine_calls"].pop()
        self.reject("Missing engine calls")

    def test_false_voluntary_finish(self):
        early = next(row for row in self.all if row["stop"] == "participant")
        early["feedback"].pop()
        self.reject("Missing voluntary stop")

    def test_continue_after_training_optimum(self):
        self.original["proposals"][0]["value"] = 1000000
        self.reject("Continued past training optimum")


if __name__ == "__main__":
    unittest.main()
