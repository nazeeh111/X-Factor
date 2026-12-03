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
