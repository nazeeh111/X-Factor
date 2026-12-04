import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"


class Commands(unittest.TestCase):
    def setUp(self):
        fixture_dir = ENGINE.parent / "tests" / ".runs"
        fixture_dir.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=fixture_dir, ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.run_dir = self.base / "run"
        self.reply = self.base / "reply.json"

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, ENGINE, *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode, 0)
        return p.stderr

    def test_manual_resume_duplicate_and_budget(self):
        self.cli("start", "Proof task", "--steps", "1", "--run", self.run_dir)
        packet = self.cli("next", self.run_dir)
        self.assertEqual(packet, self.cli("drive", self.run_dir))
        reply = dict(strategy="construct", claim="candidate", request_id="bad")
        self.reply.write_text(json.dumps(reply))
        self.cli("submit", self.run_dir, self.reply, ok=False)
        reply["request_id"] = packet["request_id"]
        self.reply.write_text(json.dumps(reply))
        for _ in range(2):
            self.assertEqual(self.cli("submit", self.run_dir, self.reply)["status"], "unresolved")
        self.assertEqual(self.cli("status", self.run_dir)["status"], "exhausted")
        self.cli("extend", self.run_dir, "1")
        self.assertEqual(len(self.cli("next", self.run_dir)["previous"]), 1)

    def test_two_commands(self):
        cfg = self.base / "config.json"
        model = 'import json,sys; p=json.load(sys.stdin); print(json.dumps(dict(request_id=p["request_id"],strategy="factor",claim="6",certificate=[2,3])))'
        check = 'import json,sys; p=json.load(sys.stdin); assert p["objective"]=="Factor 6" and p["response"]["certificate"]==[2,3]; print(json.dumps(dict(status="verified",detail="exact factorization")))'
        cfg.write_text(json.dumps(dict(model=[sys.executable, "-c", model], verifier=[sys.executable, "-c", check])))
        self.cli("start", "Factor 6", "--config", cfg, "--run", self.run_dir)
        self.assertEqual(self.cli("drive", self.run_dir)["status"], "verified")
        peer = self.base / "peer"
        self.cli("start", "Factor 7", "--run", peer)
        self.assertEqual(self.cli("next", peer)["related"][0]["prior_claim"], "6")

    def test_checker_cannot_register_evidence_by_reporting_a_digest(self):
        cfg = self.base / "config.json"
        data = b"Unregistered source"
        (self.base / "source.txt").write_bytes(data)
        reported = {
            "status": "verified",
            "detail": "Checker result",
            "evidence_sha256": {"source.txt": hashlib.sha256(data).hexdigest()},
        }
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, "-c", f"print({json.dumps(reported)!r})"])))
        self.cli("start", "Independent check", "--run", self.run_dir, "--config", cfg)
        packet = self.cli("next", self.run_dir)
        self.reply.write_text(json.dumps(dict(request_id=packet["request_id"], strategy="check", claim="found")))
        check = self.cli("submit", self.run_dir, self.reply)
        self.assertEqual(check, {"status": "verified", "detail": "Checker result"})
        self.assertEqual(self.cli("status", self.run_dir)["latest"], check)

    def test_verifier_failure_resumes_checkpoint_without_model(self):
        cfg = self.base / "config.json"
        checker = self.base / "check.py"
        checker.write_text("raise SystemExit(1)")
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, str(checker)])))
        self.cli("start", "Factor 6", "--run", self.run_dir, "--config", cfg)
        packet = self.cli("next", self.run_dir)
        self.reply.write_text(json.dumps(dict(request_id=packet["request_id"], strategy="factor", claim="six")))
        self.cli("submit", self.run_dir, self.reply, ok=False)
        self.assertEqual(self.cli("next", self.run_dir), packet)
        checker.write_text('print(' + repr('{"status":"partial","detail":"checked subclaim"}') + ')')
        result = self.cli("drive", self.run_dir)
        self.assertEqual(result["previous"][0]["check"]["status"], "partial")
        self.assertNotEqual(result["request_id"], packet["request_id"])

    def test_legacy_indented_checkpoint_resumes_and_cleans_up_after_commit(self):
        cfg = self.base / "config.json"
        checker = self.base / "check.py"
        checker.write_text("raise SystemExit(75)")
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, checker.name])))
        self.cli("start", "Count witnesses", "--run", self.run_dir, "--steps", "1", "--config", cfg)
        packet = self.cli("next", self.run_dir)
        reply = dict(request_id=packet["request_id"], strategy="count", claim="one per row",
                     certificate=[0] * 150_000)
        wire = json.dumps(reply, separators=(",", ":")).encode()
        self.assertLess(len(wire), 300_200)
        self.reply.write_bytes(wire)
        self.cli("submit", self.run_dir, self.reply, ok=False)
        checkpoint = self.run_dir / "response.json"
        self.assertEqual(checkpoint.read_bytes(), wire)

        legacy = json.dumps(reply, indent=2).encode()
        self.assertGreater(len(legacy), 1024 * 1024)
        checkpoint.write_bytes(legacy)
        self.assertEqual(self.cli("next", self.run_dir), packet)
        # The identical legacy file supplied via the external submission interface is oversized.
        self.assertIn("JSON exceeds 1 MiB", self.cli("submit", self.run_dir, checkpoint, ok=False))
        self.assertEqual(checkpoint.read_bytes(), legacy)
        checkpoint.write_bytes(legacy.replace(b'"strategy":', b'"strategy": "bogus", "strategy":', 1))
        self.assertIn("duplicate JSON key", self.cli("drive", self.run_dir, ok=False))
        checkpoint.write_bytes(legacy)
        checker.write_text(
            'import json, sys\n'
            'response = json.load(sys.stdin)["response"]\n'
            'assert response["certificate"] == [0] * 150_000\n'
            'print(json.dumps(dict(status="verified", detail="150000 witnesses")))\n'
        )
        result = self.cli("drive", self.run_dir)
        self.assertEqual((result["status"], result["completed"]), ("verified", 1))
        self.assertEqual(json.loads((self.run_dir / "state.json").read_bytes())["history"][0]["response"], reply)
        self.assertFalse(checkpoint.exists())

        # A process can stop after the state commit and before unlinking the response.
        checkpoint.write_bytes(legacy)
        self.assertEqual(self.cli("status", self.run_dir), result)
        self.assertFalse(checkpoint.exists())

    def test_prompt_model_at_wire_limit_reuses_augmented_checkpoint(self):
        limit = 1024 * 1024
        reply = dict(strategy="count", claim="full certificate", certificate="")
        reply["certificate"] = "x" * (limit - len(json.dumps(reply, separators=(",", ":"))))
        wire = json.dumps(reply, separators=(",", ":")).encode()
        self.assertEqual(len(wire), limit)
        self.reply.write_bytes(wire)
        model = ('from pathlib import Path\nimport sys\n'
                 'with Path("inferences").open("a") as log: print("call", file=log)\n'
                 'sys.stdout.buffer.write(Path("reply.json").read_bytes())')
        cfg = self.base / "config.json"
        checker = self.base / "check.py"
        checker.write_text("raise SystemExit(75)")
        cfg.write_text(json.dumps(dict(prompt_model=[sys.executable, "-c", model],
                                       verifier=[sys.executable, checker.name])))
        self.cli("start", "Count bytes", "--run", self.run_dir, "--steps", "1", "--config", cfg)
        packet = self.cli("next", self.run_dir)
        self.cli("drive", self.run_dir, ok=False)
        checkpoint = self.run_dir / "response.json"
        self.assertGreater(checkpoint.stat().st_size, limit)
        expected = dict(reply, request_id=packet["request_id"])
        self.assertEqual(json.loads(checkpoint.read_bytes()), expected)
        checker.write_text(
            'import json, sys\nfrom pathlib import Path\n'
            'response = json.load(sys.stdin)["response"]\n'
            'assert response.pop("request_id")\n'
            'assert response == json.loads(Path("reply.json").read_bytes())\n'
            'print(json.dumps(dict(status="verified", detail="complete certificate")))\n'
        )
        self.assertEqual(self.cli("drive", self.run_dir)["status"], "verified")
        entry, = json.loads((self.run_dir / "state.json").read_bytes())["history"]
        self.assertEqual((entry["origin"], entry["response"]), ("recovered checkpoint", expected))
        self.assertEqual((self.base / "inferences").read_text().splitlines(), ["call"])
        self.assertFalse(checkpoint.exists())

    def test_recheck_with_config_retries_a_verifier_failure_without_a_duplicate_revision(self):
        cfg = self.base / "config.json"
        checker = self.base / "check.py"
        checker.write_text("raise SystemExit(75)\n")
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, str(checker)], evidence_files=["check.py"])))
        self.cli("start", "Factor 6", "--run", self.run_dir)
        packet = self.cli("next", self.run_dir)
        response = dict(request_id=packet["request_id"], strategy="factor", claim="six", certificate=[2, 3])
        self.reply.write_text(json.dumps(response))
        self.cli("submit", self.run_dir, self.reply)

        self.cli("recheck", self.run_dir, "--config", cfg, ok=False)
        statepath = self.run_dir / "state.json"
        paused = json.loads(statepath.read_text())
        self.assertEqual(len(paused["configuration_history"]), 1)
        self.assertEqual(paused["history"][0]["response"], response)
        self.assertNotIn("rechecks", paused)
        self.assertFalse((self.run_dir / "response.json").exists())

        checker.write_text(
            'import json, sys\n'
            'packet = json.load(sys.stdin)\n'
            'assert packet["objective"] == "Factor 6" and packet["response"]["certificate"] == [2, 3]\n'
            'print(json.dumps(dict(status="verified", detail="exact factorization")))\n'
        )
        self.assertEqual(self.cli("recheck", self.run_dir, "--config", cfg)["status"], "verified")
        recovered = json.loads(statepath.read_text())
        self.assertEqual(len(recovered["history"]), 1)
        self.assertEqual(len(recovered["configuration_history"]), 1)
        self.assertEqual(recovered["rechecks"][0]["revision"], 1)

    def test_recheck_with_config_preserves_a_checkpointed_response(self):
        cfg = self.base / "config.json"
        checker = self.base / "check.py"
        checker.write_text(
            'import json, sys\n'
            'packet = json.load(sys.stdin)\n'
            'if packet["response"].get("certificate") == "pending":\n'
            '    raise SystemExit(1)\n'
            'print(json.dumps(dict(status="partial", detail="checked subclaim")))\n'
        )
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, str(checker)])))
        self.cli("start", "Factor 6", "--run", self.run_dir, "--config", cfg)
        packet = self.cli("next", self.run_dir)
        self.reply.write_text(json.dumps(dict(request_id=packet["request_id"], strategy="factor", claim="six")))
        self.cli("submit", self.run_dir, self.reply)
        packet = self.cli("next", self.run_dir)
        self.reply.write_text(json.dumps(dict(
            request_id=packet["request_id"], strategy="factor", claim="six", certificate="pending")))
        self.cli("submit", self.run_dir, self.reply, ok=False)
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, "-c", "raise SystemExit(2)"])))
        state = self.run_dir / "state.json"
        checkpoint = self.run_dir / "response.json"
        old = (state.read_bytes(), checkpoint.read_bytes())

        self.cli("recheck", self.run_dir, "--config", cfg, ok=False)
        self.assertEqual((state.read_bytes(), checkpoint.read_bytes()), old)

    def test_malformed_model_response_is_charged_and_retried(self):
        model = self.base / "model.py"
        model.write_text("""import sys,json
p = json.load(sys.stdin)
if not p["previous"]:
    print("invalid response")
else:
    print(json.dumps(dict(request_id=p["request_id"], strategy="construct", claim="witness", certificate=[1,2,3])))
""")
        cfg = self.base / "config.json"
        cfg.write_text(json.dumps(dict(model=[sys.executable,str(model)],verifier=[
            sys.executable,str(ENGINE.parent/"integrations"/"three_cubes.py")])))
        self.cli("start","Sum of three cubes for 36","--config",cfg,"--run",self.run_dir,"--steps","2")
        result = self.cli("drive",self.run_dir)
        self.assertEqual((result["status"],result["completed"]),("verified",2))
