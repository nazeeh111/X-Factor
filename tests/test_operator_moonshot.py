import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class OperatorMoonshot(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.run_dir = self.project / "run"
        self.config = self.project / "config.json"
        self.goal = self.project / "objective.txt"
        self.goal.write_bytes(b"Check the exact calibration count.\r\n")
        checker = self.project / "check.py"
        checker.write_text(
            'import json, sys\n'
            'v = json.load(sys.stdin)["response"]["certificate"] == 42\n'
            'print(json.dumps({"status": "verified" if v else "unresolved", "detail": "Exact count"}))\n'
        )
        self.settings = {"verifier": [sys.executable, "check.py"], "memory": False}
        self.config.write_text(json.dumps(self.settings))
        self.start = ["--goal-file", self.goal, "--config", self.config, "--run", self.run_dir,
                      "--steps", "3", "--learning", "off", "--knowledge", "isolated"]

    def cli(self, program, *args, reply=None, ok=True):
        p = subprocess.run([sys.executable, str(ROOT / program), *map(str, args)], cwd=self.project,
                           input=json.dumps(reply) if reply is not None else None,
                           text=True, capture_output=True, timeout=12)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        return p.stderr

    def state(self):
        return json.loads((self.run_dir / "state.json").read_bytes())

    def answer(self, packet, count, **extra):
        return {"request_id": packet["request_id"], "strategy": "Count directly.",
                "claim": "The count equals the candidate.", "certificate": count, **extra}

    def test_start_and_return_to_focused_with_checker_only(self):
        first = self.cli("research", *self.start, "--hail-mary")
        self.assertEqual(first["pathway"], {"mode": "moonshot", "origin": "operator", "after_attempt": 0})
        self.assertNotIn("research_check", first)
        self.assertEqual(first["objective"].encode(), self.goal.read_bytes())
        second = self.cli("xfactor.py", "submit", self.run_dir, "-", "--next", reply=self.answer(first, 17))
        switch = {"to": "focused", "trigger": "falsifiable_subclaim", "evidence": [1],
                  "rationale": "The first count failed the independent calculation.",
                  "next_test": "Check the revised count against the calibration equation."}
        third = self.cli("xfactor.py", "submit", self.run_dir, "-", "--next",
                         reply=self.answer(second, 23, pathway_change=switch))
        self.assertEqual(third["pathway"]["mode"], "focused")
        self.assertEqual(third["remaining"], 1)
        self.cli("xfactor.py", "submit", self.run_dir, "-", reply=self.answer(third, 42))
        before = (self.run_dir / "state.json").read_bytes()
        result = self.cli("research", "--resume", self.run_dir, "--moonshot")
        self.assertEqual(result["status"], "verified")
        self.assertEqual((self.run_dir / "state.json").read_bytes(), before)
        self.assertEqual(self.state()["config"]["knowledge"], "isolated")

    def test_resume_reissues_only_the_unanswered_native_request(self):
        original = self.cli("research", *self.start)
        changed = self.cli("research", "--resume", self.run_dir, "--moonshot")
        self.assertNotEqual(original["request_id"], changed["request_id"])
        self.assertEqual(changed["remaining"], 3)
        self.assertEqual(changed, self.cli("research", "--resume", self.run_dir, "--hail-mary"))
        self.assertIn("stale", self.cli("xfactor.py", "submit", self.run_dir, "-",
                                        reply=self.answer(original, 42), ok=False))
        self.assertEqual(self.state()["moonshot_requests"], [0])
        self.cli("xfactor.py", "cancel", self.run_dir)
        self.assertEqual(self.cli("research", "--resume", self.run_dir, "--moonshot")["status"], "cancelled")

    def test_resume_checks_saved_candidate_before_applying_new_direction(self):
        first = self.cli("research", *self.start)
        saved = self.answer(first, 23)
        (self.run_dir / "response.json").write_text(json.dumps(saved))
        next_packet = self.cli("research", "--resume", self.run_dir, "--moonshot")
        self.assertEqual(self.state()["history"][0]["response"], saved)
        self.assertEqual(next_packet["pathway"]["after_attempt"], 1)
        self.assertEqual(next_packet["remaining"], 2)

    def test_configured_host_keeps_issued_request_then_receives_operator_pathway(self):
        model = self.project / "model.py"
        model.write_text(
            'import json, sys\n'
            'p=json.load(sys.stdin)\n'
            'with open("packets", "a") as out: print(json.dumps(p), file=out)\n'
            'print(json.dumps(dict(request_id=p["request_id"], strategy="Enumerate", claim="Count", '
            'certificate=42 if p.get("pathway", {}).get("mode")=="moonshot" else 23)))\n'
        )
        self.config.write_text(json.dumps(dict(self.settings, model=[sys.executable, str(model)])))
        self.cli("xfactor.py", "start", *self.start)
        first = self.cli("xfactor.py", "next", self.run_dir)
        result = self.cli("research", "--resume", self.run_dir, "--hail-mary")
        seen = [json.loads(row) for row in (self.project / "packets").read_text().splitlines()]
        self.assertEqual(seen[0], first)
        self.assertEqual(seen[1]["pathway"]["origin"], "operator")
        self.assertEqual((result["status"], result["completed"]), ("verified", 2))
