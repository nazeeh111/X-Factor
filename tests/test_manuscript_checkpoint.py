from datetime import datetime, timezone
import json
import unittest

import test_manuscript as fixtures


class ManuscriptCheckpoint(unittest.TestCase):
    def test_later_working_notes_flag_only_the_affected_submissions(self):
        run = fixtures.ManuscriptExport()
        run.setUp()
        self.addCleanup(run.doCleanups)
        run.start(verifier_scope="claim")
        note = "The instrument recorded the opposite sign. Private research note."
        run.cli("xfactor.py", "context", run.run_dir, "Initial working note.")
        first = run.submit(certificate=fixtures.CERTIFICATE)
        before = json.loads(run.export())
        self.assertNotIn("later_researcher_context", before["primary"])
        proof = run.directory / "proof.json"
        proof.write_text(json.dumps(dict(request_id=first, certificate=fixtures.CERTIFICATE)))
        run.cli("xfactor.py", "check-claim", run.run_dir, "--attempt", "1",
                "--config", run.config, "--certificate", proof)
        run.cli("xfactor.py", "context", run.run_dir, note)
        run.cli("xfactor.py", "recheck", run.run_dir)
        pending = json.loads(run.export())
        self.assertTrue(pending["primary"]["later_researcher_context"])
        self.assertEqual(pending["primary"]["statement"], before["primary"]["statement"])
        self.assertTrue(pending["supplementary"][0]["later_researcher_context"])
        self.assertNotIn(note, json.dumps(pending))
        run.submit(certificate=fixtures.CERTIFICATE)
        updated = json.loads(run.export())
        self.assertNotIn("later_researcher_context", updated["primary"])
        self.assertTrue(updated["supplementary"][0]["later_researcher_context"])

    def test_checkpoints_preserve_only_the_latest_scientific_submission(self):
        run = fixtures.ManuscriptExport()
        run.setUp()
        self.addCleanup(run.doCleanups)
        run.start(live_research=True, verifier_scope="claim")
        source = dict(url="https://registry.test/routes", version="1", title="Route registry",
                      accessed_on=datetime.now(timezone.utc).date().isoformat(), observation="Fixture")
        request = run.submit(research_check=run.assessment("intake", [source]),
                             certificate=fixtures.CERTIFICATE, sources=[source])
        run.cli("xfactor.py", "recheck", run.run_dir)
        proof = json.loads(run.export())["primary"]
        self.assertEqual(proof["record"]["request_id"], request)
        self.assertEqual(proof["record"]["recheck"], 1)

        run.submit(novelty_review=fixtures.STATEMENT)
        packet = json.loads(run.export())
        self.assertEqual(packet["primary"], proof)
        self.assertEqual(packet["literature"]["pending_for_checked_claim"], fixtures.STATEMENT)

        network = run.directory / "network.json"
        original = network.read_bytes()
        network.write_bytes(original + b"\n")
        stale = json.loads(run.export())["primary"]
        self.assertEqual(stale["evidence_status"], "needs_recheck")
        self.assertIsNone(stale["statement"])
        self.assertNotIn("certificate", stale)
        network.write_bytes(original)

        rejected = run.submit(research_check=run.assessment("novelty", [source], candidate=fixtures.STATEMENT),
                              certificate={"cost": 0})
        run.submit(novelty_review=fixtures.STATEMENT)
        primary = json.loads(run.export())["primary"]
        self.assertEqual(primary["record"]["request_id"], rejected)
        self.assertEqual(primary["checker_status"], "unresolved")
        self.assertNotIn("certificate", primary)
