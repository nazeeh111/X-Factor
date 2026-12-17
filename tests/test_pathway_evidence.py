"""Corrections and registered evidence must qualify a saved research direction."""
import json
import unittest

import test_research_policy as protocol


class PathwayEvidence(unittest.TestCase):
    def setUp(self):
        self.fixture = protocol.ResearchProtocol()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.run = self.fixture.run
        self.input = self.fixture.folder / "reading.txt"
        self.input.write_text("2")
        (self.fixture.folder / "check.py").write_text(
            'from pathlib import Path\nimport json\n'
            'print(json.dumps({"status":"partial","verified_claim":"The reading is " + Path("reading.txt").read_text(),'
            '"detail":"Independent fixture measurement."}))\n'
        )
        self.fixture.write_config(evidence_files=["reading.txt", "check.py"])
        self.fixture.start(steps=12)

    def submit(self, **fields):
        return self.fixture.submit(self.fixture.packet(), **fields)

    def switch(self, evidence):
        change = self.fixture.change("moonshot", "structural_bottleneck", evidence)
        self.submit(certificate=1, pathway_change=change)
        return self.fixture.packet()

    def note(self, attempt):
        self.fixture.engine("context", self.run, "--attempt", attempt, "--", "The specimen orientation was corrected.")

    def test_scoped_notes_after_decision_and_assessed_source(self):
        self.submit(certificate=1, research_check=protocol.assessment())
        self.note(1)
        self.assertTrue(self.fixture.packet()["research_check"]["latest_intake"]["later_researcher_context"])
        self.submit(certificate=2)
        original = self.switch([protocol.SOURCE])
        self.assertNotIn("needs_review", original["pathway"])
        self.note(2)  # Neither source assessment nor pathway decision.
        unrelated = self.fixture.packet()
        self.assertNotIn("needs_review", unrelated["pathway"])
        self.fixture.engine("context", self.run, "--attempt", 1, "--", "New source record supersedes the earlier specimen.")
        corrected = self.fixture.packet()
        self.assertTrue(corrected["pathway"]["needs_review"])
        self.assertIn("Reconcile", corrected["guidance"])
        self.assertNotEqual(unrelated["request_id"], corrected["request_id"])
        self.assertEqual(corrected, self.fixture.packet())

    def test_changed_older_citation_refreshes_pending_request_and_recheck(self):
        self.submit(certificate=1, research_check=protocol.assessment())
        self.input.write_text("3")
        self.fixture.engine("recheck", self.run, "--attempt", 1)
        # Earlier checkpoints can date a recheck by time rather than attempt count.
        path = self.run / "state.json"
        state = json.loads(path.read_bytes())
        del state["rechecks"][0]["after_attempt"]
        path.write_text(json.dumps(state))
        original = self.switch([1])
        self.assertNotIn("needs_review", original["pathway"])
        # The later submissions have no checker-bound measurements of their own.
        for _ in range(5):
            self.submit(tool_call={"name": "unavailable", "input": {}})
        before = self.fixture.packet()
        self.assertNotIn("needs_review", before["pathway"])
        self.input.write_text("4")
        rejected = self.fixture.submit(before, success=False, certificate=1)
        self.assertIn("refreshed", rejected.stderr)
        changed = self.fixture.packet()
        self.assertNotEqual(before["request_id"], changed["request_id"])
        self.assertTrue(changed["pathway"]["needs_review"])
        self.assertIn("attempt 1", changed["guidance"])
        self.input.write_text("3")
        self.assertNotIn("needs_review", self.fixture.packet()["pathway"])
        self.input.write_text("4")
        self.fixture.engine("recheck", self.run, "--attempt", 1)
        self.assertTrue(self.fixture.packet()["pathway"]["needs_review"])
