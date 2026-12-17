import json
import shlex
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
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

    def test_derived_integer_bound_ties_and_does_not_compete_with_continuous_scores(self):
        raw = {"numerator": 401, "denominator": 2}
        for value in (raw, 200):
            verdict = dict(status="partial", detail="Upper bound",
                           progress_metric=dict(self.metric, value=value, integer_bound="upper"))
            with mock.patch.object(xfactor, "invoke", return_value=verdict):
                self.submit(certificate={"weights": [200]})
        measured = self.packet()["checked_progress"]
        self.assertEqual(measured["relationship"], "tied_best")
        self.assertEqual(measured["best"], dict(attempt=1, value=raw, effective_value=200))
        self.submit(certificate={"weights": [201]})
        current = self.packet()["checked_progress"]
        self.assertNotIn("integer_bound", current)
        self.assertEqual(current["best"], dict(attempt=3, value=201))

    def test_malformed_measure_explains_why_the_witness_cannot_be_ranked(self):
        verdict = dict(status="partial", detail="Feasible", progress_metric=dict(self.metric, value="5"))
        with mock.patch.object(xfactor, "invoke", return_value=verdict):
            result = self.submit(certificate={"weights": [5]})
        self.assertEqual(result["status"], "partial")
        self.assertIn("numerator", result["metric_warning"])
        self.assertNotIn("checked_progress", self.packet())

    def test_live_progress_and_portable_handoff_keep_the_best_current_witness(self):
        self.state["steps"] = 3
        for value in (7, 3, 9):
            self.submit(certificate={"weights": [value]})
        progress = xfactor.progress_snapshot(self.root)
        self.assertEqual(progress["completed_rounds"], 3)
        self.assertEqual(progress["best_checked"]["attempt"], 2)
        self.assertEqual(progress["best_checked"]["value"], 3)
        self.assertEqual(progress["best_checked"]["scope"], "positive integer weights")
        handoff = xfactor.handoff_note(self.root, self.state)
        self.assertIn("total weight = 3", handoff)
        self.assertIn("#/history/1/response/certificate", handoff)
        self.assertIn("Resume from the checked certificate at attempt 2", handoff)
        self.state["user_context"] = [{"after_attempt": 3, "applies_to_attempt": 2, "text": "Review weight 3."}]
        xfactor.save(self.root / "state.json", self.state)
        self.assertEqual(xfactor.progress_snapshot(self.root)["best_checked"]["value"], 7)
        self.checker.write_text(self.checker.read_text() + "# revised\n")
        self.assertNotIn("best_checked", xfactor.progress_snapshot(self.root))
        self.assertNotIn("Strongest comparable result", xfactor.handoff_note(self.root, self.state))

    def test_native_first_packet_preserves_the_budget_without_a_numeric_checker(self):
        raw = subprocess.check_output([
            sys.executable, str(ROOT / "research"), "--native", "--run", str(self.root / "native"),
            "--involvement", "autonomous", "Prove a qualitative implication",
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

    def test_primary_and_supplementary_receipts_share_one_fresh_snapshot_per_packet(self):
        # The receipt statements and expected digests can differ even when they
        # depend on the same input files.
        self.state["cwd"] = str(self.root.resolve())  # Normal CLI configuration resolves the working directory.
        source = self.checker.read_text().replace(
            "detail='Feasible weights',", "detail='Feasible weights', verified_claim='Measured ' + str(sum(weights)),")
        self.checker.write_text(source)
        self.submit(certificate={"weights": [3]})
        config = self.root / "claim-config.json"
        config.write_text(json.dumps(self.config))
        certificate = self.root / "candidate.json"
        request = self.state["history"][0]["response"]["request_id"]

        def check_claim(weight):
            certificate.write_text(json.dumps(dict(request_id=request, certificate={"weights": [weight]})))
            args = SimpleNamespace(attempt=1, config=config, certificate=certificate)
            xfactor.check_claim(self.root, self.state, args)

        check_claim(3)
        self.checker.write_text(source + "# revised input\n")
        check_claim(5)

        def statuses():
            with mock.patch.object(xfactor, "evidence_snapshot", wraps=xfactor.evidence_snapshot) as snapshot:
                packet = self.packet()
                self.assertEqual(snapshot.call_count, 1)
            recent = packet["supplementary_checks"]["recent"]
            return (packet["previous"][-1]["check"]["status"], {item.get("verified_claim") for item in recent
                    if item["status"] == "partial"}, sum(item["status"] == "needs_recheck" for item in recent))

        self.assertEqual(statuses(), ("unresolved", {"Measured 5"}, 1))
        self.checker.unlink()
        self.assertEqual(statuses(), ("unresolved", set(), 2))
        self.checker.write_text(source)
        self.assertEqual(statuses(), ("partial", {"Measured 3"}, 1))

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
        self.assertEqual(self.packet()["checked_progress"]["best"]["value"], 3)
        xfactor.equip(self.root, self.state, dict(self.config, verifier_scope="claim"), str(self.root))
        self.assertNotIn("checked_progress", self.packet())
        # A recheck of a boundary attempt belongs to the newly selected revision.
        self.state["rechecks"] = [dict(attempt=12, revision=1, check=self.state["history"][-1]["check"])]
        self.assertEqual(self.packet()["checked_progress"]["best"], dict(attempt=12, value=4))

    def test_conditional_measurements_with_unusable_premises_stay_unranked_on_reload(self):
        check = dict(status="conditional", detail="Voucher required.", verified_claim="Feasible.",
                     progress_metric=self.metric)
        for assumptions in (None, "", [], {}, [" "], {"tariff": None}, False, [2]):
            with self.subTest(assumptions=assumptions):
                with mock.patch.object(xfactor, "invoke", return_value=dict(check, assumptions=assumptions)):
                    verdict = self.submit(certificate=1)
                self.assertEqual(verdict["progress_metric"], self.metric)
                reopened = xfactor.read_record(self.root / "state.json")
                self.assertNotIn("checked_progress", xfactor.prompt(self.root, reopened))
        self.assertFalse(xfactor.unchanged_finding(check, dict(check, detail="Full tariff required.")))
        for flags in ({"rebate": 0, "bands": [1, 2]}, {"rebate": False, "bands": [1, 2]}):
            result = dict(check, assumptions=flags)
            with mock.patch.object(xfactor, "invoke", return_value=result):
                self.submit(certificate=1)
            ranked = self.packet()["checked_progress"]
            self.assertEqual(ranked["best"]["attempt"], len(self.state["history"]))
            self.assertEqual(ranked["assumptions"], flags)

    def test_conditional_detail_can_qualify_even_an_explicit_assumption(self):
        common = dict(status="conditional", assumptions={"currency": "credits"}, verified_claim="Route feasible.")
        for cost, detail in ((2, "Subsidy applies."), (7, "Standard tariff."), (8, "Standard tariff.")):
            verdict = dict(common, detail=detail, progress_metric=dict(self.metric, value=cost))
            with mock.patch.object(xfactor, "invoke", return_value=verdict):
                self.submit(certificate=cost)
        self.assertEqual(self.packet()["checked_progress"]["best"], {"value": 7, "attempt": 2})
        changed = dict(verdict, detail="Subsidy applies.")
        self.assertFalse(xfactor.unchanged_finding(verdict, changed))
        self.assertEqual(xfactor.changed_check_fields(verdict, changed), ["detail"])
        self.state["rechecks"] = [dict(attempt=3, revision=0, check=self.state["history"][2]["check"] | changed)]
        old = self.packet()["previous"][-1]["revised_from"]["historical_check"]
        self.assertEqual((old["detail"], old["assumptions"]), ("Standard tariff.", {"currency": "credits"}))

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

    def test_native_restart_rechecks_the_buried_witness_on_the_new_inputs(self):
        run = self.root / "run with spaces"
        factor = self.root / "factor"
        factor.write_text("2")
        self.checker.write_text(
            "import json, pathlib, sys\n"
            "r = json.load(sys.stdin)['response']\n"
            "w = r['certificate']['weight']\n"
            "v = w * int(pathlib.Path('factor').read_text())\n"
            "c = dict(status='unresolved', detail='Weight must be positive')\n"
            "if w > 0: c = dict(status='partial', detail='Measured candidate', progress_metric=dict("
            "name='cost', scope='example family', direction='min', value=v))\n"
            "print(json.dumps(c))\n")
        cfg = self.root / "config.json"
        cfg.write_text(json.dumps(dict(self.config, evidence_files=[self.checker.name, factor.name])))
        objective = "Find a minimum-cost feasible construction."

        def call(program, *args, payload=None, fail=False):
            proc = subprocess.run([sys.executable, ROOT / program, *map(str, args)], text=True,
                                  capture_output=True, input=json.dumps(payload) if payload else None)
            if fail:
                self.assertNotEqual(proc.returncode, 0)
                return proc.stderr
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)

        packet = call("research", "--native", "--run", run, "--steps", "8", "--config", cfg, objective)
        replies = []
        for weight in (11, 3, 6, 8, 7, 10, -1):
            replies.append(dict(request_id=packet["request_id"], strategy="measure", claim="candidate",
                                certificate={"weight": weight}))
            call("xfactor.py", "submit", run, "-", payload=replies[-1])
            packet = call("research", "--resume", run)
        self.assertEqual(packet["checked_progress"]["best"], {"attempt": 2, "value": 6})
        self.assertNotIn("recheck_candidate", packet)
        factor.write_text("3")
        stale = call("research", "--resume", run)
        hint = stale["recheck_candidate"]
        self.assertEqual(hint["historical_best"], {"attempt": 2, "value": 6})
        self.assertEqual((hint["changed_inputs"], hint["request_id"]), (["factor"], replies[1]["request_id"]))
        self.assertNotIn("checked_progress", stale)
        self.assertTrue(stale["previous"][-1]["check"]["needs_recheck"])
        self.assertEqual(stale["previous"][-1]["historical_check"]["detail"], "Weight must be positive")

        # Direct reconstruction baseline independently reruns every original witness on the new inputs.
        scores = []
        for number, reply in enumerate(replies, 1):
            raw = subprocess.check_output([sys.executable, self.checker], cwd=self.root, text=True,
                                          input=json.dumps(dict(objective=objective, response=reply)))
            if metric := json.loads(raw).get("progress_metric"):
                scores.append((metric["value"], number))
        expected, winner = min(scores)
        self.assertEqual(winner, hint["historical_best"]["attempt"])
        checkpoint = run / "response.json"
        checkpoint.write_text(json.dumps(dict(request_id=stale["request_id"], strategy="pending", claim="candidate")))
        self.assertIn("outstanding", call("xfactor.py", "recheck", run, "--attempt", winner, fail=True))
        self.assertTrue(checkpoint.exists())
        checkpoint.unlink()
        for invalid in (0, -1, len(replies) + 1):
            self.assertIn("existing research attempt", call("xfactor.py", "recheck", run, "--attempt", invalid, fail=True))
        command = shlex.split(hint["recheck_command"])
        self.assertEqual(command[-2:], ["--attempt", str(winner)])
        verdict = json.loads(subprocess.check_output(command, cwd=self.root, text=True))
        self.assertEqual(verdict["progress_metric"]["value"], expected)
        resumed = call("research", "--resume", run)
        self.assertNotEqual(resumed["request_id"], stale["request_id"])
        self.assertEqual((resumed["objective"], resumed["remaining"]), (objective, 1))
        self.assertNotIn("recheck_candidate", resumed)
        self.assertEqual(resumed["checked_progress"]["best"], dict(attempt=winner, value=expected))
        self.assertEqual(resumed["checked_progress"]["relationship"], "unmeasured")
        self.assertEqual(resumed["previous"][-1]["check"], stale["previous"][-1]["check"])
        receipt = call("xfactor.py", "status", run, "--attempt", winner)
        self.assertEqual((receipt["certificate"], receipt["request_id"], receipt["evidence_status"]),
                         (replies[winner - 1]["certificate"], hint["request_id"], "current"))
        self.assertEqual(receipt["effective_check"], verdict)
        # A recheck of an older witness can establish the most recently checked snapshot.
        factor.write_text("4")
        again = call("research", "--resume", run)
        self.assertEqual(again["recheck_candidate"]["historical_best"], dict(attempt=winner, value=expected))
        self.assertNotIn("checked_progress", again)
        factor.write_text("3")
        resumed = call("research", "--resume", run)
        # An exhausted run may have nonconsecutive rechecks on both sides of a configuration change.
        last = dict(replies[-1], request_id=resumed["request_id"])
        call("xfactor.py", "submit", run, "-", payload=last)
        cfg.write_text(json.dumps(dict(self.config, evidence_files=[self.checker.name, factor.name], timeout=10)))
        latest = call("xfactor.py", "recheck", run, "--config", cfg)
        self.assertEqual(latest["detail"], "Weight must be positive")
        call("xfactor.py", "recheck", run, "--attempt", winner)
        terminal = call("research", "--resume", run)
        self.assertEqual((terminal["objective"], terminal["status"], terminal["completed"]), (objective, "exhausted", 8))
        self.assertEqual(terminal["latest"], latest)
        self.assertEqual(terminal["checked_progress"]["best"], dict(attempt=winner, value=expected))
        self.assertEqual(call("xfactor.py", "status", run, "--attempt", 3)["evidence_status"], "superseded")
        self.assertEqual(call("xfactor.py", "status", run, "--attempt", winner)["evidence_status"], "current")
        factor.write_text("5")
        terminal = call("research", "--resume", run)
        self.assertTrue(terminal["latest"]["needs_recheck"])
        self.assertEqual(terminal["historical_latest"]["detail"], "Weight must be positive")
        self.assertEqual(terminal["recheck_candidate"]["historical_best"], dict(attempt=winner, value=expected))
        self.assertNotIn("checked_progress", terminal)
