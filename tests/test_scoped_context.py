"""Follow two checked submissions across scoped and unscoped researcher notes."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

from integrations import study_lessons
import test_manuscript as fixtures


class ScopedContext(unittest.TestCase):
    def setUp(self):
        self.case = fixtures.ManuscriptExport()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.run = self.case.run_dir
        checker = self.case.directory / "bound.py"
        checker.write_text(
            "import json, sys\n"
            "n = json.load(sys.stdin)['response']['certificate']\n"
            "print(json.dumps(dict(status='partial', detail='Count the squares.', "
            "verified_claim=f'The square of {n} is {n*n}.', "
            "progress_metric=dict(name='square', scope='recorded integers', direction='max', value=n*n))))\n")
        self.case.start(objective="Compute integer square values.", verifier=[sys.executable, checker.name],
                        evidence_files=[checker.name])
        self.first = self.case.submit(certificate=3, claim="The square of 3 is 9.")
        self.case.submit(certificate=4, claim="The square of 4 is 16.")
        proof = self.case.directory / "supplement.json"
        proof.write_text(json.dumps(dict(request_id=self.first, certificate=3)))
        receipt = json.loads(self.case.cli("xfactor.py", "check-claim", self.run, "--attempt", "1",
                                           "--config", self.case.config, "--certificate", proof))
        self.receipt = Path(receipt["source"]).stem
        self.peer = self.case.directory / "peer"
        self.case.cli("xfactor.py", "start", "Compute integer square values.", "--run", self.peer,
                      "--knowledge", "project", "--knowledge-root", self.case.directory)

    def command(self, *args):
        return subprocess.run([sys.executable, fixtures.ROOT / args[0], *args[1:]],
                              text=True, capture_output=True, timeout=20)

    def test_notes_bind_to_their_attempt_and_never_become_peer_or_teaching_content(self):
        first_peer = json.loads(self.case.cli("xfactor.py", "next", self.peer))
        self.assertEqual(first_peer["related"][0]["attempt"], 2)
        self.case.cli("integrations/passes.py", "practice", self.run, "--start-local", "--attempt", "2")
        before = json.loads(self.case.cli("xfactor.py", "next", self.run))
        private = "The second input used the wrong calibration unit, private fixture 742."
        add = self.case.cli("xfactor.py", "context", self.run, "--attempt", "2", private)
        self.assertEqual(json.loads(add)["applies_to_attempt"], 2)
        after = json.loads(self.case.cli("xfactor.py", "next", self.run))
        self.assertNotEqual(after["request_id"], before["request_id"])
        self.assertEqual(after["user_context"][0], dict(after_attempt=2, applies_to_attempt=2, text=private))
        self.assertEqual(after["checked_progress"]["best"]["attempt"], 1)
        self.assertFalse(json.loads(self.case.cli("xfactor.py", "context", self.run, "--attempt", "2", private))["added"])
        self.assertIn("existing research attempt", self.command("xfactor.py", "context", self.run, "--attempt", "3", private).stderr)
        recheck = json.loads(self.case.cli("xfactor.py", "recheck", self.run, "--attempt", "2"))
        self.assertTrue(recheck["later_researcher_context"])
        self.assertEqual(recheck["verified_claim"], "The square of 4 is 16.")

        peer = json.loads(self.case.cli("xfactor.py", "next", self.peer))
        self.assertEqual(peer["request_id"], first_peer["request_id"])
        self.assertEqual({lead["attempt"] for lead in peer["related"]}, {1})
        packet = json.loads(self.case.export("--prior-attempt", "1"))
        self.assertTrue(packet["primary"]["later_researcher_context"])
        self.assertNotIn("later_researcher_context", packet["prior_findings"][0])
        self.assertNotIn("later_researcher_context", packet["supplementary"][0])
        self.assertEqual(set(study_lessons.catalog(self.run)[1]), {"1", self.receipt})
        learn = self.case.cli("integrations/passes.py", "learn", self.run)
        self.assertTrue(json.loads(learn)["finding"]["later_researcher_context"])
        self.assertNotIn("The square of 4 is 16.", learn)
        replay = self.case.cli("integrations/passes.py", "lesson", self.run, "--answers")
        self.assertIn("The square of 3 is 9.", replay)
        self.assertNotIn("The square of 4 is 16.", replay)
        handoff = self.case.cli("xfactor.py", "report", self.run, "--handoff")
        self.assertIn("working notes after this submission", handoff)
        review = json.loads(self.case.cli("integrations/passes.py", "review", self.run, "--evidence-first"))
        self.assertTrue(review["later_researcher_context"])
        self.assertNotIn("proposition", review)
        private_page = self.case.directory / "notebook.html"
        self.case.cli("integrations/notebook.py", self.run, "--output", private_page)
        self.assertIn("later researcher note", private_page.read_text())
        blocked = self.command("integrations/passes.py", "practice", self.run, "--handoff")
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("later researcher note", blocked.stderr)
        self.assertNotIn(private, json.dumps([peer, packet, learn, replay, handoff, review,
                                              private_page.read_text(), blocked.stderr]))

        # The same bytes may be supplied for a distinct finding. A later submission can use both.
        other = self.case.cli("xfactor.py", "context", self.run, "--attempt", "1", private)
        self.assertTrue(json.loads(other)["added"])
        self.assertEqual(json.loads(self.case.cli("xfactor.py", "next", self.peer))["related"], [])
        self.assertEqual(study_lessons.catalog(self.run)[1], {})
        report = self.case.cli("xfactor.py", "report", self.run)
        rechecks, supplements = report.split("## Independent recheck")[1].split("## Supplementary claim checks")
        self.assertIn("later researcher note", rechecks)
        self.assertIn("later researcher note", supplements)
        self.case.submit(certificate=5, claim="The square of 5 is 25.")
        final = json.loads(self.case.export("--prior-attempt", "2"))
        self.assertNotIn("later_researcher_context", final["primary"])
        self.assertTrue(final["prior_findings"][0]["later_researcher_context"])
        self.assertTrue(final["supplementary"][0]["later_researcher_context"])
        self.assertEqual(set(study_lessons.catalog(self.run)[1]), {"3"})

    def test_unscoped_legacy_note_keeps_its_cutoff(self):
        # Older inline notes carried only these two fields.
        state = json.loads(self.case.state.read_bytes())
        state["user_context"] = [dict(text="Legacy context for the first value.", after_attempt=1)]
        self.case.state.write_text(json.dumps(state))
        packet = json.loads(self.case.export("--prior-attempt", "1"))
        self.assertNotIn("later_researcher_context", packet["primary"])
        self.assertTrue(packet["prior_findings"][0]["later_researcher_context"])
        self.assertEqual(set(study_lessons.catalog(self.run)[1]), {"2"})
        self.case.cli("xfactor.py", "context", self.run, "Both counters need recalibration.")
        self.assertEqual(study_lessons.catalog(self.run)[1], {})
        self.assertEqual(json.loads(self.case.cli("xfactor.py", "next", self.peer))["related"], [])

    def test_peer_fast_path_waits_for_a_checked_submission_that_saw_the_note(self):
        self.case.cli("xfactor.py", "context", self.run, "--attempt", "2", "Reconcile this scale.")
        checker = self.case.directory / "bound.py"
        checker.write_text(checker.read_text().replace("status='partial'", "status='verified'"))
        self.case.cli("xfactor.py", "recheck", self.run, "--attempt", "2")
        config = json.loads(self.case.config.read_text())
        self.case.config.write_text(json.dumps(dict(config, reuse_verified=True)))

        def successor(name):
            run = self.case.directory / name
            self.case.cli("xfactor.py", "start", "Compute integer square values.", "--run", run,
                          "--config", self.case.config)
            return json.loads(self.case.cli("xfactor.py", "drive", run))

        self.assertIn("request_id", successor("waiting"))
        self.case.submit(certificate=4, claim="The square of 4 is 16.")
        self.assertEqual(successor("reconciled")["status"], "verified")
