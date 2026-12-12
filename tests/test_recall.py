"""An explicit search uses its current grant without changing a saved question."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import xfactor
from integrations.prior_findings import related_findings

ROOT = Path(__file__).resolve().parents[1]


def experiment(subject, *statements, **cfg):
    history = [dict(check=dict(status="partial", detail=s, verified_claim=s),
                    response=dict(request_id=f"old-{i}", certificate=[i]))
               for i, s in enumerate(statements, 1)]
    return dict(objective=subject, config=cfg, history=history, status="exhausted")


class Search(unittest.TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.home = Path(td.name).resolve()
        bank = self.home/"research-runs"
        self.reader = bank/"reader"
        self.reader.mkdir(parents=True)
        self.peer = bank/"observation"
        self.peer.mkdir()
        self.state = dict(objective="Await the new sediment maps.", config=dict(
            knowledge="project", knowledge_root=str(self.home)), history=[], steps=7,
            pending=dict(request_id="awaiting-original"),
            user_context=[dict(after_attempt=0, text="Do not use the hourly estimates.")])
        self.old = experiment("Observe noise in a three-axis accelerometer at Ashburn.",
                              "The vertical noise floor is 12 nanometres.",
                              "The horizontal noise floor is 17 nanometres.")
        self.query = "Compare both horizontal and vertical noise floors at Ashburn."
        self.save()

    def save(self):
        xfactor.save(self.reader/"state.json", self.state)
        xfactor.save(self.peer/"state.json", self.old)

    def read(self, query):
        out = StringIO()
        with redirect_stdout(out):
            xfactor.main(["recall", str(self.reader), "--", query])
        return json.loads(out.getvalue())

    def test_cli_access_does_not_change_question_notes_budget_or_checkpoint(self):
        def inventory():
            return {file:file.read_bytes() for file in self.home.rglob("*") if file.is_file()}
        before = inventory()
        response = json.loads(subprocess.check_output(
            [sys.executable,"-B","-S",ROOT/"research","--recall",self.reader,self.query],
            cwd=self.home, timeout=120))
        self.assertEqual({r["attempt"] for r in response}, {1, 2})
        self.assertTrue(all(r["evidence"]["status"] == "unresolved" for r in response))
        self.assertNotIn("hourly", str(response))
        self.assertEqual(response, self.read(self.query))
        self.assertEqual(before, inventory())

    def test_empty_subject_and_invalid_scope_never_enable_lookup(self):
        with self.assertRaises(ValueError):
            self.read("  ")
        for state in (self.old, self.state):
            original = state["config"]
            for flag in (dict(memory=False), dict(knowledge="isolated")):
                state["config"] = dict(original, **flag)
                self.save()
                self.assertEqual(self.read(self.query), [])
            state["config"] = original
        self.state["configuration_history"] = [{"config": {"memory":False}}]
        self.save()
        self.assertEqual(self.read(self.query), [])

    def test_same_lab_does_not_imply_same_quantity_or_dimensionality(self):
        self.assertFalse(self.read("What material was used for circuit insulation in the Ashburn accelerometer?"))
        self.assertFalse(self.read("Measure the vertical noise floor in the six-axis accelerometer at Ashburn."))
        leads = self.read("Measure the vertical noise floor in the 3-axis accelerometer at Ashburn.")
        self.assertEqual(leads[0]["attempt"], 1)
        self.assertEqual(len(leads), 1)

    def test_distinctive_measurement_transfers_across_different_project_titles(self):
        question = "Could sample aliasing affect a rapidly varying seismic waveform?"
        checked = experiment("Qualify the motion sensor.", "Test identified sample aliasing at 20 Hz.")
        row, = related_findings([(self.peer, checked)], question)
        self.assertEqual(row["evidence"]["status"], "unresolved")
        checked["objective"] = "Detect sample aliasing."
        checked["history"][0]["check"]["verified_claim"] = "The material lasts a year."
        self.assertFalse(related_findings([(self.peer, checked)], question))

    def test_ambiguous_measures_stay_distinct_and_statements_outrank_premises(self):
        peer = experiment("Compare harmonic distortion of the Alto sound card.",
                          "Alto harmonic distortion rises in decibels.",
                          "Alto harmonic distortion falls in percent.")
        records = [(self.peer, peer)]
        both = related_findings(records, "Compare both Alto harmonic distortion measures.")
        self.assertEqual({r["attempt"] for r in both}, {1, 2})
        lead = related_findings(records, "What was Alto harmonic distortion?",
                                context_note=(7,"Use decibels for this display."))
        self.assertEqual(lead[0]["attempt"], 1)
        self.assertEqual(lead[0]["context_note"], 7)
