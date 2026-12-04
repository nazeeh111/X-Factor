from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"


class ClaimChecks(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.run_dir = self.base / "run"
        self.config = self.base / "scope.json"
        self.certificate = self.base / "certificate.json"
        self.workdir = self.base / "checker"
        self.evidence = self.workdir / "evidence"
        self.evidence.mkdir(parents=True)
        self.calls = self.workdir / "calls.log"
        self.weights = self.evidence / "weights.json"
        self.weights.write_text("[2, 3]")
        self.checker = self.evidence / "checker.py"
        self.checker.write_text("""import json
import sys
from pathlib import Path

packet = json.load(sys.stdin)
assert packet["objective"] == "Find the optimum."
assert packet["response"].keys() == {"request_id", "certificate"}
with Path("calls.log").open("a") as log:
    log.write("called\n")
if packet["response"]["certificate"] != {"witness": [0, 1]}:
    print(json.dumps({"status": "unresolved", "detail": "Bad witness"}))
else:
    total = sum(json.loads(Path("evidence/weights.json").read_text()))
    claim = f"A feasible witness has value {total}."
    print(json.dumps({"status": "verified", "detail": "Checked witness", "verified_claim": claim}))
""".replace('called\n', 'called\\n'))
        self.settings = dict(verifier=[sys.executable, "evidence/checker.py"], workdir="checker",
                             evidence_root="evidence", evidence_files=["checker.py", "weights.json"])
        self.config.write_text(json.dumps(self.settings))
        self.cli("start", "Find the optimum.", "--run", self.run_dir, "--steps", "3")
        for claim in ("The optimum is 999.", "Try a second representation."):
            packet = self.cli("next", self.run_dir)
            response = self.base / "reply.json"
            response.write_text(json.dumps(dict(request_id=packet["request_id"],
                                                strategy="Search candidates", claim=claim)))
            self.cli("submit", self.run_dir, response)
        self.envelope = dict(request_id=packet["request_id"], certificate={"witness": [0, 1]})
        self.certificate.write_text(json.dumps(self.envelope))

    def cli(self, *args, failure=None):
        result = subprocess.run([sys.executable, ENGINE, *args], capture_output=True, text=True)
        if failure:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(failure, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout if args[0] == "report" else json.loads(result.stdout)

    def check_claim(self, *, attempt="2", failure=None):
        return self.cli("check-claim", self.run_dir, "--attempt", attempt,
                        "--config", self.config, "--certificate", self.certificate, failure=failure)

    def follow_up(self, name, objective, **config):
        run = self.base / name
        settings = self.base / f"{name}.json"
        settings.write_text(json.dumps({"live_research": True, **config}))
        self.cli("start", objective, "--run", run, "--config", settings)
        return self.cli("next", run)

    def test_large_legacy_receipt_reaches_peer_and_practice(self):
        self.checker.write_text("""import json, sys
from pathlib import Path
values = json.load(sys.stdin)["response"]["certificate"]
weights = json.loads(Path("evidence/weights.json").read_text())
valid = values == weights * 65000
print(json.dumps({"status": "partial" if valid else "unresolved", "detail": "Checked every pair.",
                  "verified_claim": "Every repeated pair has weight five."}))
""")
        self.envelope["certificate"] = [2, 3] * 65000
        self.certificate.write_text(json.dumps(self.envelope, separators=(",", ":")))
        receipt = Path(self.check_claim()["source"])
        receipt.write_text(json.dumps(json.loads(receipt.read_text()), indent=2))
        self.assertGreater(receipt.stat().st_size, 1024 * 1024)
        lead, = self.follow_up("repeated", "Characterize the weight of a repeated pair.")["related"]
        self.assertEqual(lead["record"], str(receipt))
        self.assertEqual(lead["evidence"]["status"], "unresolved")
        output = subprocess.check_output([sys.executable, ENGINE.parent / "integrations/passes.py",
                                          "practice", self.run_dir, "--start-local", "--claim", receipt.stem])
        self.assertIn("Every repeated pair has weight five.", output.decode())

    def test_related_live_run_receives_current_supplementary_claim_as_a_lead(self):
        objective = "Classify feasible witness bounds for cubic cells."
        before = self.follow_up("before", objective)
        self.assertEqual(before["related"], [])
        registered = self.check_claim()

        packet = self.follow_up("related", objective)
        lead, = packet["related"]
        self.assertEqual(lead["record"], registered["source"])
        self.assertEqual(lead["prior_claim"], registered["check"]["verified_claim"])
        self.assertEqual((lead["attempt"], lead["request_id"]), (2, self.envelope["request_id"]))
        self.assertEqual(lead["scope"], "supplementary claim")
        self.assertEqual(lead["evidence"]["historical_status"], "verified")
        self.assertEqual(lead["evidence"]["status"], "unresolved")
        self.assertEqual(packet["research_check"]["required"], "intake")
        self.assertEqual(self.cli("status", self.base / "related")["completed"], 0)
        resumed = self.cli("next", self.base / "before")
        self.assertEqual(resumed["request_id"], before["request_id"])
        self.assertEqual(resumed["related"], [lead])
        pending = json.loads((self.base / "related" / "state.json").read_text())["pending"]
        self.assertEqual(pending["related"], [])
        self.assertEqual(self.follow_up("irrelevant", "Find spectral decay of Gaussian kernels.")["related"], [])
        self.assertEqual(self.follow_up("receiver-off", objective, memory=False)["related"], [])

        self.weights.write_text("[5, 7]")
        self.assertEqual(self.follow_up("stale", objective)["related"], [])
        resumed = self.cli("next", self.base / "related")
        self.assertEqual(resumed["request_id"], packet["request_id"])
        self.assertEqual(resumed["related"], [])
        self.check_claim()
        lead, = self.follow_up("rechecked", "Bound witness value in an integer relaxation.")["related"]
        self.assertEqual(lead["prior_claim"], "A feasible witness has value 12.")

    def test_related_supplementary_claim_respects_past_opt_out_in_either_run(self):
        objective = "Bound the feasible witness in a cubic cell."
        self.check_claim()
        self.assertEqual(len(self.follow_up("disclosed", objective)["related"]), 1)
        private = self.base / "private.json"
        public = self.base / "public.json"
        private.write_text(json.dumps({"memory": False}))
        public.write_text(json.dumps({"memory": True}))
        receiver = self.base / "receiver"
        self.follow_up("receiver", objective, memory=False)
        self.cli("equip", receiver, "--config", public)
        self.assertEqual(self.cli("next", receiver)["related"], [])
        self.cli("equip", self.run_dir, "--config", private)
        self.assertEqual(self.follow_up("private-source", objective)["related"], [])
        self.cli("equip", self.run_dir, "--config", public)
        self.assertEqual(self.follow_up("past-private-source", objective)["related"], [])
        self.assertEqual(self.cli("next", self.base / "disclosed")["related"], [])

    def test_related_supplementary_claim_ignores_corrupt_misbound_and_symlinked_records(self):
        objective = "Bound the feasible witness in a cubic cell."
        source = Path(self.check_claim()["source"])
        original = source.read_text()
        source.write_text("{malformed record")
        self.assertEqual(self.follow_up("corrupt", objective)["related"], [])

        unrelated = json.loads(original)
        unrelated["response"]["request_id"] = "different-run-2"
        binding = {k: v for k, v in unrelated.items() if k not in ("check", "checked_at")}
        digest = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()
        source.with_name(f"{digest}.json").write_text(json.dumps(unrelated))
        self.assertEqual(self.follow_up("misbound", objective)["related"], [])

        private = self.run_dir / ".learner-practice"
        private.mkdir()
        sidecar = private / source.name
        sidecar.write_text(original)
        source.unlink()
        self.assertEqual(self.follow_up("learner-only", objective)["related"], [])
        source.symlink_to(sidecar)
        self.assertEqual(self.follow_up("symlinked-file", objective)["related"], [])
        source.unlink()
        moved = self.base / "moved-claim-checks"
        source.parent.rename(moved)
        (moved / source.name).write_text(original)
        source.parent.symlink_to(moved, target_is_directory=True)
        self.assertEqual(self.follow_up("symlinked-directory", objective)["related"], [])

    def test_registered_claim_and_concurrent_repeat_leave_primary_run_untouched(self):
        pending = self.cli("next", self.run_dir)
        state_path = self.run_dir / "state.json"
        before = state_path.read_bytes()
        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = pool.map(lambda _: self.check_claim(), range(2))
        self.assertEqual(first, second)
        self.assertEqual(self.calls.read_text().splitlines(), ["called"])
        self.assertEqual(state_path.read_bytes(), before)
        self.assertEqual(first["scope"], "supplementary claim")
        self.assertEqual(first["attempt"], 2)
        self.assertEqual(first["check"]["verified_claim"], "A feasible witness has value 5.")
        self.assertEqual(first["check"]["evidence_sha256"]["weights.json"],
                         hashlib.sha256(self.weights.read_bytes()).hexdigest())
        self.assertEqual(json.loads(Path(first["source"]).read_text())["response"], self.envelope)

        status = self.cli("status", self.run_dir)
        self.assertEqual(status["status"], "active")
        self.assertEqual(status["latest"]["status"], "unresolved")
        current = self.cli("next", self.run_dir)
        checks = current.pop("supplementary_checks")
        self.assertEqual(pending, current)
        self.assertEqual(checks, status["supplementary_checks"])
        self.assertEqual(checks["count"], 1)
        self.assertIn("A feasible witness has value 5.", self.cli("report", self.run_dir))

    def test_evidence_drift_withdraws_claim_until_a_new_check(self):
        original = self.check_claim()
        self.weights.write_text("[5, 7]")
        changed = self.cli("status", self.run_dir)["supplementary_checks"]["recent"][0]
        self.assertEqual(changed["status"], "needs_recheck")
        self.assertNotIn("verified_claim", changed)
        self.assertEqual(self.cli("next", self.run_dir)["supplementary_checks"]["recent"][0], changed)
        self.assertNotIn("A feasible witness has value 5.", self.cli("report", self.run_dir))
        renewed = self.check_claim()
        self.assertEqual(renewed["source"], original["source"])
        self.assertEqual(renewed["check"]["verified_claim"], "A feasible witness has value 12.")
        self.assertNotEqual(renewed["check"]["evidence_sha256"], original["check"]["evidence_sha256"])
        self.assertEqual(self.calls.read_text().splitlines(), ["called", "called"])

    def test_objective_attempt_and_wrong_submission_are_rejected(self):
        self.check_claim(attempt="3", failure="recorded attempt")
        self.check_claim(attempt="1", failure="request_id does not match")
        self.certificate.write_text(json.dumps(dict(self.envelope, objective="Different objective")))
        self.check_claim(failure="objective does not match")
        self.certificate.write_text(json.dumps(dict(self.envelope, certificate={"witness": [0, 0]})))
        self.check_claim(failure="Bad witness")
        self.assertNotIn("supplementary_checks", self.cli("status", self.run_dir))

    def test_configured_checker_and_declared_evidence_and_established_claim_are_required(self):
        self.config.write_text(json.dumps(dict(self.settings, verifier=[])))
        self.check_claim(failure="configured verifier argv")
        self.config.write_text(json.dumps(dict(self.settings, evidence_files=[])))
        self.check_claim(failure="declared evidence_files")
        self.config.write_text(json.dumps(self.settings))
        self.checker.write_text('print(\'{"status":"verified","detail":"Unspecified claim"}\')')
        self.check_claim(failure="did not establish a claim")
        self.assertNotIn("supplementary_checks", self.cli("status", self.run_dir))

    def test_during_check_evidence_change_is_rejected(self):
        self.checker.write_text(
            'from pathlib import Path\n'
            'Path("evidence/weights.json").write_text("[8, 9]")\n'
            'print(\'{"status":"verified","detail":"Checked","verified_claim":"Value 17"}\')\n'
        )
        self.check_claim(failure="verification inputs changed during the check")
        self.assertNotIn("supplementary_checks", self.cli("status", self.run_dir))
