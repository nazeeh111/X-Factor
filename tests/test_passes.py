import fcntl
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrations import passes


class OptionalPasses(unittest.TestCase):
    def setUp(self):
        self.finding = {
            "status": "verified",
            "detail": "Checked for both cases.",
            "verified_claim": "The result holds for both cases.",
            "evidence_sha256": {"checker.py": "digest"},
            "proof_complexity": {"unit": "steps", "value": 4},
        }
        self.response = {"request_id": "req", "strategy": "test", "claim": "both",
                         "certificate": {"steps": 4}}
        self.state = {"objective": "Prove the result for both cases.",
                      "config": {"verifier": ["checker"]},
                      "history": [{"response": self.response, "check": self.finding}]}
        self.basis = passes.proof_basis(self.state, self.finding)
        self.proposal = {"basis": self.basis, "certificate": {"steps": 2}}

    def test_simplify_requires_current_basis(self):
        with patch.object(passes.xfactor, "verify") as verify:
            with self.assertRaisesRegex(ValueError, "current basis"):
                passes.compare(self.state, self.finding, self.basis, dict(self.proposal, basis="old"))
            verify.assert_not_called()

    def test_simplification_keeps_objective_and_only_changes_certificate(self):
        lower = {"unit": "steps", "value": 2}
        candidate = dict(self.finding, proof_complexity=lower)
        with patch.object(passes.xfactor, "verify", side_effect=[self.finding, candidate]) as verify:
            receipt = passes.compare(self.state, self.finding, self.basis, self.proposal)
        self.assertEqual(receipt["decision"], "accept_companion")
        self.assertEqual(verify.call_args.args, (self.state, dict(self.response, certificate={"steps": 2})))
        self.assertEqual(self.state["history"][0]["response"]["certificate"], {"steps": 4})

    def test_simplify_retains_better_measured_proof_of_weaker_statement(self):
        lower = {"unit": "steps", "value": 2}
        result = dict(self.finding, verified_claim="One case.", proof_complexity=lower)
        with patch.object(passes.xfactor, "verify", side_effect=[self.finding, result]):
            self.assertEqual(passes.compare(self.state, self.finding, self.basis, self.proposal)["decision"], "retain")

    def test_simplify_retains_when_verifier_rejects_or_cannot_check(self):
        with patch.object(passes.xfactor, "verify", side_effect=[self.finding, OSError("offline")]):
            self.assertEqual(passes.compare(self.state, self.finding, self.basis, self.proposal)["decision"], "retain")

    def test_learning_exposes_latest_finding_even_when_evidence_is_stale(self):
        stale = {"status": "unresolved", "needs_recheck": True}
        packet = passes.learning_packet(self.state, stale, "hints")
        self.assertEqual(packet["finding"], stale)
        self.assertEqual(packet["pace"], "hints")
        self.assertNotIn("request_id", packet["attempt_context"])


    def test_learning_reads_committed_state_while_drive_lock_is_held(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix=".passes-test-", dir=root) as directory:
            directory = Path(directory)
            starting = dict(self.state, history=[], status="active")
            passes.xfactor.save(directory / "state.json", starting)
            with (directory / ".lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                response = subprocess.check_output(
                    [sys.executable, str(root / "integrations" / "passes.py"),
                     "learn", str(directory), "--pace", "guided"],
                    timeout=5,
                )
            packet = json.loads(response)
            self.assertEqual(packet["objective"], self.state["objective"])
            self.assertIsNone(packet["finding"])

    def test_reconfiguration_during_verification_invalidates_companion(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix=".passes-test-", dir=root) as directory:
            directory = Path(directory)
            state_path = directory / "state.json"
            checker = directory / "checker.py"
            checker.write_text("# test verifier\n", encoding="utf-8")
            self.finding["evidence_sha256"] = passes.xfactor.evidence_snapshot(directory, ["checker.py"])
            self.state.update(cwd=str(directory), pending=None, steps=2, status="verified")
            passes.xfactor.save(state_path, self.state)
            self.proposal["basis"] = passes.proof_basis(self.state, self.finding)
            replacement = dict(self.finding, proof_complexity={"unit": "steps", "value": 2})
            config = directory / "config.json"
            config.write_text(json.dumps(self.state["config"]), encoding="utf-8")

            def verify(state, response):
                if response == self.response:
                    return self.finding
                subprocess.run([sys.executable, str(root / "xfactor.py"),
                                "equip", str(directory), "--config", str(config)],
                               check=True, capture_output=True, timeout=5)
                return replacement

            with patch.object(passes.xfactor, "verify", side_effect=verify) as checker_call:
                receipt = passes.run_pass(directory, "check-simplification", proposal=self.proposal)

            self.assertEqual(checker_call.call_count, 2)
            self.assertEqual(receipt["decision"], "retain")
            self.assertIn("changed during", receipt["detail"])
            current = json.loads(state_path.read_bytes())
            self.assertEqual(len(current["configuration_history"]), 1)
            self.assertEqual(current["history"][0]["response"], self.response)


if __name__ == "__main__":
    unittest.main()
