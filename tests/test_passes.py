import fcntl
import hashlib
import json
import os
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

    def test_simplification_preserves_both_rechecks_scope_and_exact_premises(self):
        broad = dict(self.finding, verifier_scope="claim", assumptions={"low": 0, "high": 2})
        shorter = dict(broad, proof_complexity={"unit": "steps", "value": 1})
        basis = passes.proof_basis(self.state, broad)
        proposal = dict(self.proposal, basis=basis)
        cases = [
            (broad, dict(shorter, assumptions={"high": 2, "low": 0}), "accept_companion"),
            (broad, dict(shorter, assumptions={"low": 1, "high": 1}), "retain"),
            (dict(broad, assumptions={"low": 1, "high": 1}), shorter, "retain"),
            (broad, dict(shorter, assumptions={"low": False, "high": 2}), "retain"),
            (broad, dict(shorter, verifier_scope="objective"), "retain"),
            (dict(broad, verifier_scope="objective"), shorter, "retain"),
        ]
        for baseline, replacement, expected in cases:
            with self.subTest(baseline=baseline, replacement=replacement):
                with patch.object(passes.xfactor, "verify", side_effect=[baseline, replacement]):
                    receipt = passes.compare(self.state, broad, basis, proposal)
                self.assertEqual(receipt["decision"], expected)

        explicit_null = dict(self.finding, assumptions=None, proof_complexity={"unit": "steps", "value": 1})
        with patch.object(passes.xfactor, "verify", side_effect=[self.finding, explicit_null]):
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

    def test_review_cli_exports_candidate_and_current_fingerprints_only(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix=".passes-test-", dir=root) as directory:
            run = Path(directory)
            evidence = run / "public"
            evidence.mkdir()
            specimen = evidence / "input.json"
            specimen.write_text('"raw-input"')
            self.state.update(cwd=str(run), status="status-secret", pending={"request_id": "pending-secret"})
            self.state["config"].update(
                evidence_root="public", evidence_files=["input.json"],
                model=["provider-secret"], verifier=["verifier-secret"],
            )
            self.state["history"][0]["response"].update(strategy="strategy-secret", sources=[
                {"url": "https://example.org/paper?private-query#private-fragment", "title": "Paper",
                 "accessed_on": "2026-01-01", "observation": "annotation-secret"},
                "file:///tmp/local-secret",
            ])
            self.state["history"][0]["check"] = {
                "status": "unresolved", "detail": "checker-detail-secret",
                "evidence_sha256": passes.xfactor.evidence_snapshot(evidence, ["input.json"]),
            }
            state_file = run / "state.json"
            passes.xfactor.save(state_file, self.state)
            exact_snapshot = state_file.read_bytes()
            command = [sys.executable, str(root / "integrations" / "passes.py"), "review", str(run)]
            result = subprocess.check_output(command, text=True, timeout=5)
            self.assertNotRegex(result, "secret|private-query|private-fragment|raw-input")
            self.assertEqual(state_file.read_bytes(), exact_snapshot)
            packet = json.loads(result)
            basis = packet.pop("basis")
            self.assertEqual(packet, {
                "objective": self.state["objective"], "proposition": "both",
                "certificate": {"steps": 4},
                "sources": [{"url": "https://example.org/paper", "shortened_locator": True, "title": "Paper", "accessed_on": "2026-01-01"}],
                "evidence_sha256": {"input.json": hashlib.sha256(specimen.read_bytes()).hexdigest()},
            })
            canonical = json.dumps(packet, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            self.assertEqual(basis, hashlib.sha256(canonical.encode("utf-8")).hexdigest())

            specimen.write_text('"changed-input"')
            rejected = subprocess.run(command, capture_output=True, text=True, timeout=5)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(rejected.stdout, "")
            self.assertIn("changed", rejected.stderr)
            self.assertEqual(state_file.read_bytes(), exact_snapshot)

            specimen.write_text('"raw-input"')
            self.state["config"].pop("verifier")
            self.state["history"][0]["check"].pop("evidence_sha256")
            passes.xfactor.save(state_file, self.state)
            self.assertEqual(subprocess.check_output(command, text=True, timeout=5), result)

            self.state["config"]["evidence_files"] = ["../state.json"]
            passes.xfactor.save(state_file, self.state)
            rejected = subprocess.run(command, capture_output=True, text=True, timeout=5)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(rejected.stdout, "")


class RetainedReviewEvidence(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.root = self.directory / "evidence"
        self.root.mkdir()
        self.sample = self.root / "measurement.csv"
        self.calibration = self.root / "calibration.json"
        self.sample.write_bytes(b"volume_ml\n250\n")
        self.calibration.write_bytes(b'{"density_g_per_ml":0.8}\n')
        state = {
            "objective": "Determine the mass of the measured liquid.",
            "cwd": str(self.directory),
            "config": {"evidence_root": "evidence", "evidence_files": [self.sample.name, self.calibration.name]},
            "history": [{"response": {"claim": "The mass is 200 g.", "certificate": 200}, "check": {}}],
        }
        passes.xfactor.save(self.directory / "state.json", state)
        self.packet = passes.run_pass(self.directory, "review")
        self.packet_file = self.directory / "review.json"
        self.write_packet(self.packet)
        (self.directory / "state.json").unlink()

    def write_packet(self, packet):
        self.packet_file.write_text(json.dumps(packet), encoding="utf-8")

    def test_cli_matches_only_when_all_registered_bytes_are_available(self):
        argv = [sys.executable, str(Path(passes.__file__)), "check-review-evidence",
                self.packet_file, self.root]
        before = {path: path.read_bytes() for path in (self.sample, self.calibration, self.packet_file)}
        result = subprocess.check_output(argv, text=True, timeout=5)
        self.assertEqual(json.loads(result), {"result": "match", "scope": "registered evidence byte consistency",
                                             "basis": self.packet["basis"], "files_checked": 2})
        self.assertEqual({path: path.read_bytes() for path in before}, before)
        self.calibration.write_bytes(b'{"density_g_per_ml":0.9}\n')
        failed = subprocess.run(argv, text=True, capture_output=True, timeout=5)
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(failed.stdout, "")
        self.assertIn("SHA-256 mismatch for: 'calibration.json'", failed.stderr)
        self.calibration.unlink()
        failed = subprocess.run(argv, text=True, capture_output=True, timeout=5)
        self.assertEqual(failed.returncode, 1)
        self.assertIn("missing or out-of-directory verification input: calibration.json", failed.stderr)

    def test_refuses_empty_malformed_and_trimmed_manifests(self):
        for manifest, message in (
            ({}, "nonempty registered"),
            ({self.sample.name: "wrong digest"}, "invalid path or SHA-256"),
            ({self.sample.name: self.packet["evidence_sha256"][self.sample.name]}, "basis does not match"),
        ):
            with self.subTest(manifest=manifest):
                self.write_packet(dict(self.packet, evidence_sha256=manifest))
                with self.assertRaisesRegex(ValueError, message):
                    passes.check_review_evidence(self.packet_file, self.root)

    def test_supplied_root_uses_the_registered_path_boundary(self):
        outside = self.directory / self.calibration.name
        self.calibration.rename(outside)
        self.calibration.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "out-of-directory verification input: calibration.json"):
            passes.check_review_evidence(self.packet_file, self.root)


class ScientificDraftReview(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.run = Path(self.temporary.name)
        self.path = self.run / "state.json"
        (self.run / "measurements.csv").write_text("volume_ml,density_g_per_ml\n250,0.8\n")
        self.state = {
            "objective": "Determine the mass in grams of a 250 mL liquid aliquot with density 0.8 g/mL.",
            "cwd": str(self.run), "config": {"evidence_files": ["measurements.csv"]},
            "history": [{"response": {"request_id": "secret-request", "claim": "The mass is 200 g.",
                                      "certificate": {"volume_ml": 250, "density_g_per_ml": "4/5", "mass_g": 200},
                                      "strategy": "secret-strategy"},
                         "check": {"status": "verified", "detail": "secret-verdict"},
                         "teaching": {"answer": "secret-learner"}}],
        }
        passes.xfactor.save(self.path, self.state)
        self.draft = self.run / "authorized-scientific-draft.md"

    def review(self, draft=None):
        return passes.run_pass(self.run, "review", draft=draft)

    def assert_basis(self, packet):
        body = {key: value for key, value in packet.items() if key != "basis"}
        canonical = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(packet["basis"], hashlib.sha256(canonical.encode("utf-8")).hexdigest())

    def test_cli_preserves_exact_authorized_draft_and_blinding(self):
        data = "# Mass balance\r\n\tThe 250 mL aliquot has mass 200 g.\r\nρ = 0.8 g/mL.\r\n".encode()
        self.draft.write_bytes(data)
        before = self.path.read_bytes()
        root = Path(__file__).resolve().parents[1]
        command = [sys.executable, str(root / "integrations/passes.py"), "review", str(self.run)]
        default = subprocess.check_output(command, timeout=5)
        output = subprocess.check_output([*command, "--draft", str(self.draft)], timeout=5)
        packet = json.loads(output)
        self.assertEqual(packet["draft"], {"text": data.decode(), "sha256": hashlib.sha256(data).hexdigest()})
        self.assert_basis(packet)
        for secret in ("secret-request", "secret-strategy", "secret-verdict", "secret-learner", str(self.draft)):
            self.assertNotIn(secret, output.decode())
        self.assertEqual(subprocess.check_output(command, timeout=5), default)
        self.assertNotIn("draft", json.loads(default))
        self.assertEqual(self.path.read_bytes(), before)

    def test_evidence_first_review_withholds_interpretation_and_checks_evidence(self):
        command = [sys.executable, passes.__file__, "review", self.run, "--evidence-first"]
        record = json.loads(subprocess.check_output(command, timeout=5))
        self.assertEqual(set(record), {"objective", "review_mode", "instructions", "certificate",
                                       "sources", "evidence_sha256", "basis"})
        self.assertEqual(record["review_mode"], "evidence_first")
        self.assertEqual(record["objective"], self.state["objective"])
        self.assertEqual(record["certificate"], self.state["history"][0]["response"]["certificate"])
        self.assertNotRegex(json.dumps(record), "secret-|The mass is 200 g")
        self.assert_basis(record)
        retained = self.run / "retained.json"
        retained.write_text(json.dumps(record))
        self.assertEqual(passes.check_review_evidence(retained, self.run)["files_checked"], 1)
        retained.write_text(json.dumps(dict(record, certificate=201)))
        with self.assertRaisesRegex(ValueError, "basis does not match"):
            passes.check_review_evidence(retained, self.run)
        retained.write_text(json.dumps(record))
        (self.run / "measurements.csv").write_text("changed data")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            passes.check_review_evidence(retained, self.run)
        rejected = subprocess.run([*command, "--draft", self.draft], text=True, capture_output=True)
        self.assertEqual(rejected.stdout, "")
        self.assertEqual(rejected.returncode, 2)
        self.assertIn("--evidence-first", rejected.stderr)
        with self.assertRaisesRegex(ValueError, "cannot be combined"):
            passes.run_pass(self.run, "review", draft=self.draft, evidence_first=True)

    def test_incorrect_scientific_draft_is_attached_without_false_validation(self):
        self.draft.write_text("Every 250 mL aliquot has mass -200 kg, regardless of density.\n")
        packet = self.review(self.draft)
        self.assertEqual(packet["draft"]["text"], self.draft.read_text())
        self.assertNotIn("status", packet)
        self.assertIn("quantifiers, signs, units and numerical identities", packet["draft_review_instructions"])
        self.assertIn("do not verify mathematics", packet["draft_review_instructions"])
        self.assertNotIn("format_signals", packet["draft"])
        self.assert_basis(packet)

    def test_nonprinting_signals_are_bounded_with_coordinates_and_indentation_allowed(self):
        self.draft.write_text("\t  Indented\r\nMass\t=\x08200 g\u202e.\n" + "\x00" * 40)
        packet = self.review(self.draft)
        signals = packet["draft"]["format_signals"]
        self.assertEqual(signals[:3], [
            {"code": "U+0009", "line": 2, "column": 5, "kind": "interior_tab"},
            {"code": "U+0008", "line": 2, "column": 7, "kind": "nonprinting_control"},
            {"code": "U+202E", "line": 2, "column": 13, "kind": "nonprinting_control"},
        ])
        self.assertEqual(len(signals), 32)
        self.assertEqual(packet["draft"]["format_signal_count"], 43)

    def test_private_learner_paths_and_resolved_links_are_rejected(self):
        private = self.run / ".learner-practice"
        private.mkdir()
        secret = private / "answers.md"
        secret.write_text("secret-learner")
        linked = self.run / "public-draft.md"
        linked.symlink_to(secret)
        parent_link = self.run / "alias"
        parent_link.symlink_to(private, target_is_directory=True)
        for path in (secret, linked, parent_link / "answers.md"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "private learner"):
                self.review(path)

    def test_nonregular_oversized_non_utf8_and_wrong_extension_are_rejected(self):
        fifo = self.run / "pipe.md"
        os.mkfifo(fifo)
        directory = self.run / "directory.txt"
        directory.mkdir()
        for path in (fifo, directory):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "regular file"):
                self.review(path)
        self.draft.write_bytes(b"x" * (passes.xfactor.LIMIT + 1))
        with self.assertRaisesRegex(ValueError, "at most 1 MiB"):
            self.review(self.draft)
        self.draft.write_bytes(b"\xff")
        with self.assertRaises(ValueError):
            self.review(self.draft)
        wrong = self.run / "draft.json"
        wrong.write_text("{}")
        with self.assertRaisesRegex(ValueError, "UTF-8"):
            self.review(wrong)

    def test_superseded_draft_or_snapshot_refuses_export(self):
        original = passes.read_draft
        for changed in ("draft", "replacement", "snapshot"):
            self.draft.write_text("The mass is 200 g.\n")
            passes.xfactor.save(self.path, self.state)
            calls = 0

            def supersede(path):
                nonlocal calls
                result = original(path)
                calls += 1
                if calls == 1:
                    if changed == "draft":
                        self.draft.write_text("The mass is now 201 g.\n")
                    elif changed == "replacement":
                        replacement = self.run / "replacement.md"
                        replacement.write_bytes(self.draft.read_bytes())
                        replacement.replace(self.draft)
                    else:
                        self.path.write_bytes(self.path.read_bytes() + b"\n")
                return result

            with self.subTest(changed=changed), patch.object(passes, "read_draft", side_effect=supersede):
                with self.assertRaisesRegex(ValueError, "changed"):
                    self.review(self.draft)


class SupplementaryClaimReview(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.run = Path(temporary.name)
        self.receipts = self.run / "claim-checks"
        self.receipts.mkdir()
        self.state = {
            "objective": "Bound the optimum.", "cwd": str(self.run), "config": {},
            "history": [{"response": {"request_id": "first-secret", "sources": ["https://example.org/data"]}},
                        {"response": {"request_id": "latest-secret", "claim": "Primary bound 12",
                                      "certificate": 12}, "check": {}}],
        }
        passes.xfactor.save(self.run / "state.json", self.state)
        inputs = self.run / "inputs"
        inputs.mkdir()
        self.data = inputs / "weight"
        self.data.write_bytes(b"7")
        self.record = {
            "scope": "supplementary claim", "attempt": 1, "objective": self.state["objective"],
            "cwd": str(self.run), "config": {"verifier": ["secret-checker"], "evidence_root": "inputs",
                                              "evidence_files": ["weight"]},
            "response": {"request_id": "first-secret", "certificate": [3, 4]},
            "check": {"status": "partial", "detail": "secret-verdict", "verified_claim": "The optimum is at most 7.",
                      "evidence_sha256": {"weight": hashlib.sha256(b"7").hexdigest()}},
            "checked_at": 123,
        }
        self.receipt = self.save_receipt(self.record)
        self.draft = self.run / "article.md"
        self.draft.write_bytes(b"The optimum is at most 7.\r\n")

    def save_receipt(self, record):
        binding = {key: value for key, value in record.items() if key not in {"check", "checked_at"}}
        identifier = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()
        path = self.receipts / (identifier + ".json")
        passes.xfactor.save(path, record)
        return path

    def review(self):
        return passes.run_pass(self.run, "review", draft=self.draft, claim=self.receipt.stem)

    def test_cli_selects_exact_earlier_witness_and_blinds_outcomes(self):
        script = Path(passes.__file__).resolve()
        before = {path: path.read_bytes() for path in self.run.rglob("*") if path.is_file()}
        plain = [sys.executable, str(script), "review", str(self.run), "--draft", str(self.draft)]
        primary = json.loads(subprocess.check_output(plain))
        self.assertEqual(primary["certificate"], 12)
        packet = json.loads(subprocess.check_output([*plain, "--claim", self.receipt.stem]))
        basis = packet.pop("basis")
        body = json.dumps(packet, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(body).hexdigest(), basis)
        self.assertEqual(packet, {
            "objective": self.state["objective"], "claim_receipt": {"id": self.receipt.stem, "attempt": 1},
            "proposition_role": "claim_to_review", "proposition": "The optimum is at most 7.",
            "certificate": [3, 4], "sources": [{"url": "https://example.org/data"}],
            "evidence_sha256": self.record["check"]["evidence_sha256"],
            "draft": {"text": self.draft.read_bytes().decode(), "sha256": hashlib.sha256(self.draft.read_bytes()).hexdigest()},
            "draft_review_instructions": primary["draft_review_instructions"],
        })
        self.assertEqual({path: path.read_bytes() for path in self.run.rglob("*") if path.is_file()}, before)

    def test_evidence_first_selects_only_receipt_evidence(self):
        def export():
            return passes.run_pass(self.run, "review", claim=self.receipt.stem, evidence_first=True)

        packet = export()
        self.assertEqual(packet["claim_receipt"], {"id": self.receipt.stem, "attempt": 1})
        self.assertEqual(packet["certificate"], [3, 4])
        self.assertEqual(packet["evidence_sha256"], self.record["check"]["evidence_sha256"])
        self.assertEqual(packet["sources"], [{"url": "https://example.org/data"}])
        self.assertNotRegex(json.dumps(packet), "proposition|The optimum|Primary bound|secret-")
        self.data.write_text("8")
        with self.assertRaisesRegex(ValueError, "changed"):
            export()

    def test_rejects_substituted_wrong_attempt_request_and_objective(self):
        for change, error in (({"objective": "Another objective"}, "objective"),
                              ({"scope": "primary"}, "objective"),
                              ({"attempt": True}, "attempt"), ({"attempt": 2}, "candidate"),
                              ({"response": {"request_id": "foreign", "certificate": 7}}, "candidate")):
            self.receipt = self.save_receipt(dict(self.record, **change))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                self.review()
        self.receipt = self.save_receipt(self.record)
        substitution = dict(self.record, response=dict(self.record["response"], certificate=123))
        self.receipt.write_text(json.dumps(substitution))
        with self.assertRaisesRegex(ValueError, "ID does not match"):
            self.review()

    def test_rejects_missing_symlinked_or_replaced_receipt(self):
        data = self.receipt.read_bytes()
        self.receipt.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            self.review()
        other = self.run / "other"
        other.write_bytes(data)
        self.receipt.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.review()
        self.receipt.unlink()
        self.receipt.write_bytes(data)
        def replace_receipt(_):
            other.replace(self.receipt)
            return {}

        with patch.object(passes, "draft_signals", side_effect=replace_receipt):
            with self.assertRaisesRegex(ValueError, "receipt changed"):
                self.review()
        moved = self.run / "alias"
        self.receipts.rename(moved)
        self.receipts.symlink_to(moved, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.review()
        with self.assertRaisesRegex(ValueError, "receipt ID"):
            passes.run_pass(self.run, "review", claim="../alias/" + self.receipt.stem)

    def test_rejects_withdrawn_or_stale_results_and_incomplete_manifest(self):
        for change, error in (({"status": "unresolved"}, "withdrawn"), ({"needs_recheck": True}, "withdrawn"),
                              ({"evidence_sha256": {}}, "registered inputs")):
            self.save_receipt(dict(self.record, check=dict(self.record["check"], **change)))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                self.review()
        self.save_receipt(self.record)
        self.data.write_text("8")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.review()
        self.data.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            self.review()


if __name__ == "__main__":
    unittest.main()
