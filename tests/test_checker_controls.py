import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "integrations" / "check_controls.py"
ROUTE = ROOT / "examples" / "plug-in"


class CheckerControls(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_controls(self, cases, config=None, goal=None):
        manifest = self.folder / "controls.json"
        manifest.write_text(json.dumps({"cases": cases}))
        # This process runs up to four real checkers. Their individual limits
        # come from the config. This outer guard also covers process startup.
        run = subprocess.run(
            [sys.executable, "-B", "-S", TOOL, "--controls", manifest, "--config", config or ROUTE / "config.json",
             "--goal-file", goal or ROUTE / "objective.txt"],
            cwd=self.folder, capture_output=True, text=True, timeout=120,
        )
        report = json.loads(run.stdout)
        self.assertEqual(run.returncode, 0 if report["passed"] else 1, run.stderr)
        return report

    def test_route_case_variants_and_independent_statement_expectations(self):
        route = {"cost": 7, "route": ["S", "A", "B", "T"], "labels": {"S": 0, "A": 2, "B": 3, "T": 7}}
        alternate = dict(route, labels={k: v-11 for k, v in route["labels"].items()})
        loose = {"cost": 8, "route": ["S", "B", "T"], "labels": {"S": 0, "A": 2, "B": 4, "T": 8}}
        cases = [
            {"name": "Primal and dual proof", "expected_status": "verified", "certificate": route,
             "expected_claim": "The minimum total route cost from S to T is 7."},
            {"name": "Shifted potentials", "expected_status": "verified", "certificate": alternate},
            {"name": "Feasible cost above the optimum", "expected_status": "unresolved", "certificate": loose},
        ]
        report = self.run_controls(cases)
        self.assertTrue(report["passed"])
        self.assertEqual(set(report["evidence_sha256"]), {"network.json", "objective.txt", "check.py"})
        cases[0]["expected_claim"] = "The minimum is 8."
        cases[1]["expected_status"] = "partial"
        wrong = self.run_controls(cases)
        self.assertEqual([r["passed"] for r in wrong["cases"]], [False, False, True])

    def test_partial_results_verifier_errors_and_registered_evidence_drift(self):
        goal = self.folder / "objective.txt"
        goal.write_bytes(b"Bound both margins.\r\n")
        (self.folder / "margin").write_text("42")
        (self.folder / "checker.py").write_text(
            'import json,sys\nfrom pathlib import Path\n'
            'p=json.load(sys.stdin); r=p["response"]\n'
            'assert p["objective"]=="Bound both margins.\\r\\n" and "expected_status" not in r\n'
            'if r["certificate"]=="exit": sys.exit(9)\n'
            'if r["certificate"]=="mutate": Path("margin").write_text("43")\n'
            'assert r["strategy"] == "Check one margin"\n'
            'print(json.dumps({"status":"partial","detail":"Left margin checked.","verified_claim":"Left equals 42."}))\n'
        )
        cfg = self.folder / "config.json"
        cfg.write_text(json.dumps({"verifier": [sys.executable, "checker.py"], "evidence_files": ["margin"],
                                   "model": [sys.executable, "-c", "raise AssertionError()"]}))
        case = {"name": "Left result", "expected_status": "partial", "expected_claim": "Left equals 42.",
                "response": {"strategy": "Check one margin"}, "certificate": {"left": 42}}
        crashed = dict(case, name="Checker process exits", certificate="exit", expected_status="unresolved")
        drift = dict(case, name="Checker changes evidence", certificate="mutate")
        report = self.run_controls([crashed, case, drift, dict(case, name="After mutation")], cfg, goal)
        self.assertFalse(report["passed"])
        self.assertEqual(report["case_count"], 4)
        self.assertEqual([r["passed"] for r in report["cases"]], [False, True, False])
        self.assertIn("error", report["cases"][0])
        self.assertIn("changed", report["error"])

    def test_invalid_manifest_is_rejected_before_execution(self):
        case = {"name": "n", "expected_status": "unresolved", "certificate": None}
        for cases in ([], [case, case], [dict(case, expected_status=True)], [dict(case, expected_claim=None)],
                      [dict(case, response={"certificate": 7})], [dict(case, expected_state="verified")]):
            with self.subTest(cases=cases):
                report = self.run_controls(cases)
                self.assertFalse(report["passed"])
                self.assertIn("error", report)
                self.assertNotIn("cases", report)


if __name__ == "__main__":
    unittest.main()
