import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import xfactor


ROOT = Path(xfactor.__file__).parent


class CheckedProgress(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.checker = self.root / "check.py"
        self.checker.write_text(
            "import json, sys\n"
            "weights = json.load(sys.stdin)['response']['certificate']['weights']\n"
            "assert all(type(w) is int and w > 0 for w in weights)\n"
            "print(json.dumps(dict(status='partial', detail='Feasible weights', progress_metric=dict(\n"
            "    name='total weight', scope='positive integer weights', direction='min', value=sum(weights)))))\n"
        )
        self.config = dict(verifier=[sys.executable, self.checker.name], evidence_files=[self.checker.name],
                           memory=False)
        self.state = dict(id="test", status="active", steps=32, cwd=str(self.root), config=self.config,
                          objective="Minimize total feasible weight", history=[], pending=None)
        self.metric = dict(name="total weight", scope="positive integer weights", direction="min", value=1)

    def packet(self):
        return xfactor.prompt(self.root, self.state)

    def submit(self, **fields):
        response = dict(request_id=self.packet()["request_id"], strategy="measure", claim="feasible")
        return xfactor.submit(self.root, self.state, dict(response, **fields))

    def test_native_first_packet_preserves_the_budget_without_a_numeric_checker(self):
        raw = subprocess.check_output([
            sys.executable, str(ROOT / "research"), "--native", "--run", str(self.root / "native"),
            "--learning", "off", "--involvement", "autonomous", "Prove a qualitative implication",
        ], cwd=self.root)
        packet = json.loads(raw)
        self.assertNotIn("checked_progress", packet)
        self.assertNotIn("opportunity_test", packet)
        self.assertEqual(packet["remaining"], json.loads((self.root / "native/state.json").read_text())["steps"])

    def test_terminal_resume_and_report_recover_the_strongest_earlier_witness(self):
        self.state["steps"] = 3
        for cost in (7, 3, 8):
            self.submit(certificate={"weights": [cost]})

        def cli(*args):
            return subprocess.check_output([sys.executable, str(ROOT / "xfactor.py"), *args], text=True)

        for command in ("status", "next", "drive"):
            result = json.loads(cli(command, str(self.root)))
            self.assertEqual(result["status"], "exhausted")
            self.assertEqual(result["checked_progress"]["best"], {"attempt": 2, "value": 3})
            self.assertEqual(result["latest"]["progress_metric"]["value"], 8)
        self.assertIn("Best checked total weight: 3 at attempt 2", cli("report", str(self.root)))
        self.checker.write_text(self.checker.read_text() + "# changed\n")
        self.assertNotIn("checked_progress", json.loads(cli("status", str(self.root))))
        self.assertNotIn("Best checked", cli("report", str(self.root)))

    def test_equipped_live_run_checks_a_ready_candidate_at_intake(self):
        self.config["live_research"] = True
        intake = dict(phase="intake", scope="Test intake", sources=[], coverage={
            area: {"status": "unavailable", "detail": "Offline fixture."}
            for area in ("literature", "status", "overlap")
        })
        self.assertEqual(self.packet()["research_check"]["required"], "intake")
        self.submit(certificate={"weights": [1, 1]}, research_check=intake)
        self.assertEqual(self.packet()["checked_progress"]["best"], dict(attempt=1, value=2))
        self.assertEqual(self.packet()["remaining"], self.state["steps"] - 1)

    def test_best_survives_regressions_and_record_reader_recovers_the_exact_certificate(self):
        self.config["capabilities"] = {"read_observation": {"argv": [sys.executable], "description": "existing tool"}}
        cert = {"weights": [2, 3], "witness": "extra data" * 1500}
        values = [8, 5, 6, 7, 8, 9, 10, 10]
        for attempt, value in enumerate(values, 1):
            self.submit(certificate=cert if attempt == 2 else {"weights": [value]},
                        progress_metric=dict(self.metric, value=-100))
        with mock.patch.object(xfactor, "evidence_snapshot", wraps=xfactor.evidence_snapshot) as snapshot:
            packet = self.packet()
            self.assertEqual(snapshot.call_count, 1)
        self.assertNotIn("extra data", json.dumps(packet))
        self.assertNotIn("opportunity_test", packet)
        progress = packet["checked_progress"]
        self.assertEqual(progress["best"], {"attempt": 2, "value": 5})
        self.assertEqual(progress["latest"], {"attempt": 8, "value": 10})
        self.assertEqual(progress["relationship"], "worse_than_best")
        self.assertEqual(self.packet()["request_id"], packet["request_id"])
        reader = progress["best_certificate"]
        self.assertEqual(reader["name"], packet["recorded_attempts"]["tool"])
        self.assertEqual(reader["input"], dict(attempt=2, record="certificate", page=1))
        read = self.submit(tool_call=reader)["observation"]
        self.assertEqual(read["json_text"], json.dumps(cert, separators=(",", ":"))[:4096])
        recalled = self.packet()["checked_progress"]
        self.assertEqual(recalled["best"], progress["best"])
        self.assertEqual((recalled["latest"], recalled["relationship"]), (dict(attempt=9, value=None), "unmeasured"))

    def test_rational_scores_compare_exactly_and_equivalent_ratios_tie(self):
        denominator = 10**21
        self.assertEqual(float(denominator - 1) / denominator, 1.0)
        values = [1, {"numerator": denominator - 1, "denominator": denominator},
                  {"numerator": 2*(denominator - 1), "denominator": 2*denominator}, 1]
        for i, value in enumerate(values):
            check = dict(status="partial", detail="Checked a feasible witness.",
                         progress_metric=dict(self.metric, value=value))
            with mock.patch.object(xfactor, "invoke", return_value=check):
                self.submit(certificate={"point": i})
            progress = self.packet()["checked_progress"]
            if i == 2:
                self.assertEqual(progress["relationship"], "tied_best")
        self.assertEqual(progress["best"], {"attempt": 2, "value": values[1]})
        self.assertEqual(progress["relationship"], "worse_than_best")
        for n, d in ((True, 2), (3, False), (2, 0), (1, -3), ("4", 5)):
            self.assertIsNone(xfactor.exact_measure({"numerator": n, "denominator": d}))

    def test_scope_assumptions_direction_and_latest_recheck_bound_the_comparison(self):
        def measure(value, status="partial", assumptions=None, **metric):
            check = dict(status=status, detail="checked", progress_metric=dict(self.metric, value=value, **metric))
            if assumptions is not None:
                check["assumptions"] = assumptions
            with mock.patch.object(xfactor, "invoke", return_value=check):
                self.submit(certificate={"weights": [1]})
            return self.packet()["checked_progress"]

        measure(3)
        self.assertEqual(measure(1, scope="restricted")["best"]["attempt"], 2)
        self.assertEqual(measure(7)["best"]["attempt"], 1)
        self.assertEqual(measure(8, name="other")["best"]["attempt"], 4)
        self.assertEqual(measure(20, direction="max")["best"]["attempt"], 5)
        self.assertEqual(measure(22, direction="max")["relationship"], "new_best")
        self.assertEqual(measure(22, direction="max")["relationship"], "tied_best")
        self.assertEqual(measure(15, direction="max")["best"]["attempt"], 6)
        self.assertTrue(measure(1, status="conditional", assumptions=["A"])["conditional"])
        self.assertEqual(measure(2, status="conditional", assumptions=["B"])["best"]["attempt"], 10)
        self.assertEqual(measure(2, status="conditional", assumptions=["A"])["best"]["attempt"], 9)
        self.assertEqual(measure(4)["best"]["value"], 3)
        xfactor.equip(self.root, self.state, self.config.copy(), str(self.root))
        self.assertNotIn("checked_progress", self.packet())
        # A recheck of a boundary attempt belongs to the newly selected revision.
        self.state["rechecks"] = [dict(attempt=12, revision=1, check=self.state["history"][-1]["check"])]
        self.assertEqual(self.packet()["checked_progress"]["best"], dict(attempt=12, value=4))

    def test_stale_incumbent_refreshes_pending_packet_even_outside_recent_window(self):
        self.submit(certificate={"weights": [3]})
        for i in range(5):
            self.submit(claim=str(i), tool_call={"name": "unavailable", "input": {}})
        before = self.packet()
        self.assertEqual(before["checked_progress"]["best"], dict(attempt=1, value=3))
        self.checker.write_text(self.checker.read_text() + "# new input version\n")
        checkpoint = self.root / "response.json"
        checkpoint.write_text(json.dumps({"request_id": before["request_id"]}))
        recovery = self.packet()
        self.assertEqual(recovery["request_id"], before["request_id"])
        self.assertNotIn("checked_progress", recovery)
        checkpoint.unlink()
        after = self.packet()
        self.assertNotIn("checked_progress", after)
        self.assertNotEqual(after["request_id"], before["request_id"])
        self.assertEqual(after["previous"], before["previous"])
        self.submit(certificate={"weights": [6]})
        self.assertEqual(self.packet()["checked_progress"]["best"], dict(attempt=7, value=6))

    def test_invalid_unregistered_and_author_reported_metrics_are_ignored(self):
        verdict = dict(status="partial", detail="checked")
        model_metric = dict(self.metric, value=-100)
        invalid = (None, [], dict(self.metric, value=True), dict(self.metric, value=1.0),
                   dict(self.metric, scope=" "), dict(self.metric, direction="down"),
                   dict(self.metric, extra=1), dict(self.metric, name="x" * 121))
        for metric in invalid:
            with self.subTest(metric=metric):
                output = dict(verdict)
                if metric is not None:
                    output["progress_metric"] = metric
                with mock.patch.object(xfactor, "invoke", return_value=output):
                    check = self.submit(certificate={}, progress_metric=model_metric)
                self.assertNotIn("progress_metric", check)
                self.assertNotIn("checked_progress", self.packet())
        for files, status, cert in (([], "partial", {}), (["check.py"], "unresolved", {}), (["check.py"], "partial", None)):
            self.config["evidence_files"] = files
            with mock.patch.object(xfactor, "invoke", return_value=dict(verdict, status=status, progress_metric=self.metric)):
                check = self.submit(certificate=cert)
            self.assertNotIn("progress_metric", check)
            self.assertNotIn("checked_progress", self.packet())
