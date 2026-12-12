import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"
OBJECTIVE = "Check the registered sample with an exact independent test."
DECISION = {"question": "What would you like the remaining sample check to show?", "choices": [
    {"id": "enumerate", "label": "Check each case so I can see the four individual results"},
    {"id": "reduce", "label": "Group the symmetric cases so I can understand their shared pattern"},
]}


class ResearchInvolvement(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run_dir = self.root / "run"
        self.path = self.run_dir / "state.json"
        self.config = self.root / "config.json"

    def command(self, cmd, *args, payload=None):
        return subprocess.run([sys.executable, ENGINE, cmd, *args],
                              input=json.dumps(payload) if payload is not None else None,
                              text=True, capture_output=True)

    def cli(self, cmd, *args, payload=None):
        result = self.command(cmd, self.run_dir, *args, payload=payload)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout), result.stderr

    def start(self, mode=None, *, steps=3, **config):
        self.config.write_text(json.dumps(config))
        flags = ["--involvement", mode] if mode else []
        result = self.command("start", "--run", self.run_dir, "--config", self.config,
                              "--steps", str(steps), *flags, OBJECTIVE)
        self.assertEqual(result.returncode, 0, result.stderr)

    def reply(self, packet, **fields):
        return dict(request_id=packet["request_id"], strategy="Compare two exact methods.",
                    claim="A sample is ready to check.", **fields)

    def partial_consultation(self, *, registered=True):
        evidence = self.root / "measurements.json"
        evidence.write_text(json.dumps(dict(status="partial", detail="The check covers a subset.",
                                            verified_claim="2 of 4 sample values are positive.")))
        checker = ("from pathlib import Path; assert not Path('checker-unavailable').exists(); "
                   "print(Path('measurements.json').read_text())")
        self.start("consult", verifier=[sys.executable, "-c", checker],
                   evidence_files=[evidence.name] if registered else [])
        packet, _ = self.cli("next")
        handoff, stderr = self.cli("submit", "-", payload=self.reply(packet, decision=DECISION))
        return evidence, handoff["decision"]["id"], stderr

    def test_native_consult_is_durable_and_choice_has_bounded_authority(self):
        self.start("consult")
        request, _ = self.cli("next")
        self.assertIn("consultation", request)
        self.assertNotIn("learning", request)
        reply = self.reply(request, decision=DECISION)
        handoff, stderr = self.cli("submit", "-", payload=reply)
        self.assertEqual((handoff["status"], handoff["completed"]), ("awaiting_decision", 1))
        self.assertIn("Waiting for your choice.", stderr)
        decision = handoff["decision"]
        self.assertEqual(decision["choices"], DECISION["choices"])
        saved = self.path.read_bytes()
        self.assertEqual(self.cli("submit", "-", payload=reply), (handoff, ""))
        for cmd in ("next", "drive", "status"):
            self.assertEqual(self.cli(cmd), (handoff, ""))
        bad = self.command("submit", self.run_dir, "-", payload=dict(reply, request_id="next"))
        self.assertIn("decision is pending", bad.stderr)
        for flags in (("--decide", "stale", "enumerate"), ("--decide", decision["id"], "invalid"),
                      ("--decide", decision["id"], "enumerate", "--involvement", "updates")):
            self.assertNotEqual(self.command("drive", self.run_dir, *flags).returncode, 0)
        self.assertEqual(self.path.read_bytes(), saved)

        chosen = json.loads(subprocess.check_output([*handoff["resume_argv"], "enumerate"], text=True))
        self.assertEqual(chosen["operator_decision"]["choice"], DECISION["choices"][0])
        self.assertEqual(chosen["objective"], OBJECTIVE)
        self.assertIn("existing permissions", chosen["instructions"])
        self.assertEqual(self.cli("drive", "--decide", decision["id"], "enumerate")[0], chosen)
        self.assertIn("already has a different", self.command(
            "drive", self.run_dir, "--decide", decision["id"], "reduce").stderr)
        self.cli("submit", "-", payload=self.reply(chosen, decision=DECISION))
        following, _ = self.cli("next")
        self.assertNotIn("operator_decision", following)
        self.assertNotIn("decision", json.loads(self.path.read_bytes())["history"][0]["response"])

    def test_model_packet_example_can_be_rendered_by_a_host(self):
        self.start("consult")
        request, _ = self.cli("next")
        example = request["consultation"]
        handoff, _ = self.cli("submit", "-", payload=self.reply(request, decision=example))
        self.assertEqual(handoff["status"], "awaiting_decision")
        self.assertEqual(handoff["decision"]["choices"], example["choices"])
        self.assertEqual(handoff["decision"]["question"], example["question"])

    def test_reconsider_once_with_context_without_choosing_an_option(self):
        self.start("consult", steps=4)
        first, _ = self.cli("next")
        handoff, _ = self.cli("submit", "-", payload=self.reply(first, decision=DECISION))
        saved = self.path.read_bytes()
        for flags in (("--reconsider", "stale", "--context", "new"),
                      ("--reconsider", "--context", "   "),
                      ("--reconsider", "--decide", handoff["decision"]["id"], "reduce")):
            self.assertNotEqual(self.command("drive", self.run_dir, *flags).returncode, 0)
            self.assertEqual(self.path.read_bytes(), saved)
        note = self.root / "note"
        note.write_bytes(b"Neither sample is available.\r\n")
        second = json.loads(subprocess.check_output([*handoff["reconsider_argv"], "--context-file", str(note)]))
        self.assertEqual(second["reconsidered_decision"], handoff["decision"])
        self.assertEqual(second["remaining"], 3)
        self.assertEqual(second["objective"], OBJECTIVE)
        self.assertEqual(second["user_context"], [dict(after_attempt=1, text="Neither sample is available.\r\n")])
        self.assertNotIn("operator_decision", second)
        self.assertEqual(second, self.cli("next")[0])
        # A reply that repeats the old menu verbatim doesn't force the operator to discard it again.
        self.cli("submit", "-", payload=self.reply(second, decision=DECISION, reconsidered_decision=handoff["decision"]))
        third, _ = self.cli("next")
        self.assertNotIn("reconsidered_decision", third)
        revised = dict(DECISION, question="Which archived sample should we use?")
        another, _ = self.cli("submit", "-", payload=self.reply(third, decision=revised))
        self.assertEqual(another["decision"]["question"], revised["question"])
        self.assertNotEqual(subprocess.run(handoff["reconsider_argv"], capture_output=True).returncode, 0)
        self.assertEqual(self.cli("status")[0]["decision"], another["decision"])
        fourth = json.loads(subprocess.check_output(
            [sys.executable, ENGINE.parent / "research", "--resume", self.run_dir, "--reconsider", "--context", "Archived records only."]))
        self.assertEqual(fourth["remaining"], 1)
        self.assertEqual(fourth["reconsidered_decision"], another["decision"])
        self.cli("submit", "-", payload=self.reply(fourth, decision=DECISION))
        terminal, _ = self.cli("status")
        self.assertEqual((terminal["status"], terminal["completed"]), ("exhausted", 4))
        state = json.loads(self.path.read_bytes())
        self.assertEqual(state["involvement"], "consult")
        self.assertNotIn("reconsidered_decision", state["history"][1]["response"])
        self.assertFalse(state.get("operator_decisions"))

    def test_context_with_explicit_choice_still_checks_the_scientific_basis(self):
        for changed in (False, True):
            with self.subTest(changed=changed):
                self.run_dir = self.root / str(changed)
                evidence, decision_id, _ = self.partial_consultation()
                if changed:
                    evidence.write_text("Changed measurement")
                result = subprocess.run(
                    [sys.executable, ENGINE.parent / "research", "--resume", self.run_dir,
                     "--context", "Start with the archived sample.", "--decide", decision_id, "reduce"],
                    text=True, capture_output=True)
                if changed:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("does not match", result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    packet = json.loads(result.stdout)
                    self.assertEqual(packet["operator_decision"]["choice"]["id"], "reduce")
                    self.assertEqual(packet["user_context"][0]["text"], "Start with the archived sample.")

    def test_external_model_stops_and_retries_the_answered_round(self):
        model = self.root / "model.py"
        model.write_text('''import json
from pathlib import Path
import sys

request = json.load(sys.stdin)
log = Path("requests.jsonl")
previous_calls = log.read_text().splitlines() if log.exists() else []
with log.open("a") as stream:
    print(json.dumps(request), file=stream)
reply = dict(request_id=request["request_id"], strategy="test", claim="sample")
if not previous_calls:
    reply["decision"] = %r
elif len(previous_calls) == 1:
    sys.exit(75)
else:
    reply["certificate"] = request["operator_decision"]["choice"]["id"]
    reply["operator_decision"] = request["operator_decision"]
print(json.dumps(reply))
''' % DECISION)
        checker = self.root / "checker.py"
        checker.write_text('''import json
import sys

reply = json.load(sys.stdin)["response"]
assert "decision" not in reply and "operator_decision" not in reply
status = "verified" if reply.get("certificate") == "reduce" else "unresolved"
print(json.dumps(dict(status=status, detail="Checked independently.")))
''')
        self.start("consult", model=[sys.executable, str(model)], verifier=[sys.executable, str(checker)])
        handoff, _ = self.cli("drive")
        self.assertEqual(handoff["status"], "awaiting_decision")
        self.assertEqual(self.cli("drive"), (handoff, ""))
        log = self.root / "requests.jsonl"
        self.assertEqual(len(log.read_text().splitlines()), 1)
        flags = ("--decide", handoff["decision"]["id"], "reduce")
        self.assertNotEqual(self.command("drive", self.run_dir, *flags).returncode, 0)
        finished, stderr = self.cli("drive", *flags)
        self.assertEqual((finished["status"], finished["completed"]), ("verified", 2))
        self.assertIn("assessment verified", stderr)
        original, interrupted, retried = (json.loads(line) for line in log.read_text().splitlines())
        self.assertIn("consultation", original)
        self.assertEqual(interrupted, retried)
        self.assertEqual(retried["operator_decision"]["choice"], DECISION["choices"][1])
        self.assertEqual(self.cli("drive", *flags), (finished, ""))
        self.assertEqual(len(log.read_text().splitlines()), 3)

    def test_later_packets_recover_only_the_latest_applicable_preference(self):
        outcome = self.root / "verdict.json"
        check = dict(status="partial", verified_claim="Two samples passed.", detail="Counted independently.",
                     assumptions=["calibrated"])
        outcome.write_text(json.dumps(check))
        checker = ("import json, sys; from pathlib import Path; reply=json.load(sys.stdin)['response']; "
                   "assert not {'decision', 'operator_decision', 'previous_operator_decision'} & reply.keys(); "
                   "print(Path('verdict.json').read_text())")
        self.start("consult", steps=6, verifier=[sys.executable, "-c", checker])
        first, _ = self.cli("next")
        question, _ = self.cli("submit", "-", payload=self.reply(first, certificate={}, decision=DECISION))
        first_id = question["decision"]["id"]
        second, _ = self.cli("drive", "--decide", first_id, "enumerate")
        self.cli("submit", "-", payload=self.reply(second, certificate={}))
        third, _ = self.cli("next")
        self.assertNotIn("operator_decision", third)
        self.assertEqual(third["previous_operator_decision"], second["operator_decision"])
        self.assertEqual(self.cli("next")[0], third)
        quiet, _ = self.cli("drive", "--involvement", "updates")
        self.assertNotIn("previous_operator_decision", quiet)
        third, _ = self.cli("drive", "--involvement", "consult")
        follow_up = dict(DECISION, question="What should the next set of samples show?")
        question, _ = self.cli("submit", "-", payload=self.reply(
            third, certificate={}, decision=follow_up, previous_operator_decision=third["previous_operator_decision"]))
        second_id = question["decision"]["id"]
        fourth, _ = self.cli("drive", "--decide", second_id, "reduce")
        self.assertNotIn("previous_operator_decision", fourth)
        self.cli("submit", "-", payload=self.reply(fourth, certificate={}))
        fifth, _ = self.cli("next")
        self.assertEqual(fifth["previous_operator_decision"], fourth["operator_decision"])
        self.assertNotEqual(first_id, fifth["previous_operator_decision"]["id"])

        outcome.write_text(json.dumps(dict(check, assumptions=["uncalibrated"])))
        self.cli("recheck", "--attempt", "3")
        self.assertNotEqual(self.command("submit", self.run_dir, "-", payload=self.reply(fifth)).returncode, 0)
        revised, _ = self.cli("next")
        self.assertNotEqual(revised["request_id"], fifth["request_id"])
        self.assertNotIn("operator_decision", revised)
        self.assertNotIn("previous_operator_decision", revised)
        history = json.loads(self.path.read_bytes())["history"]
        self.assertTrue(all("previous_operator_decision" not in item["response"] for item in history))

    def test_switching_away_from_consult_releases_the_pause(self):
        self.start("consult")
        request, _ = self.cli("next")
        handoff, _ = self.cli("submit", "-", payload=self.reply(request, decision=DECISION))
        packet, stderr = self.cli("drive", "--involvement", "updates")
        self.assertEqual(stderr, "")
        self.assertNotIn("consultation", packet)
        self.assertNotIn("operator_decision", packet)
        self.assertEqual(packet, self.cli("next")[0])
        self.assertNotEqual(self.command("drive", self.run_dir, "--decide", handoff["decision"]["id"],
                                         "enumerate").returncode, 0)
        consulted, _ = self.cli("drive", "--involvement", "consult")
        self.assertIn("consultation", consulted)
        self.assertNotEqual(packet["request_id"], consulted["request_id"])

    def test_verification_recovery_commits_the_question_then_terminal_recheck_releases_it(self):
        outcome = self.root / "verdict.json"
        checker = "from pathlib import Path; print(Path('verdict.json').read_text())"
        self.start("consult", verifier=[sys.executable, "-c", checker])
        packet, _ = self.cli("next")
        interrupted = self.command("submit", self.run_dir, "-", payload=self.reply(packet, decision=DECISION))
        self.assertNotEqual(interrupted.returncode, 0)
        self.assertTrue((self.run_dir / "response.json").is_file())
        outcome.write_text(json.dumps(dict(status="unresolved", detail="Independent check remains open.")))
        recovered, _ = self.cli("drive")
        self.assertEqual(recovered["status"], "awaiting_decision")
        self.assertEqual(recovered["completed"], 1)
        self.assertFalse((self.run_dir / "response.json").exists())

        outcome.write_text(json.dumps(dict(status="verified", detail="Independent check verified the objective.")))
        self.assertEqual(self.cli("recheck")[0]["status"], "verified")
        self.assertEqual(self.cli("next")[0]["status"], "verified")
        self.assertNotEqual(self.command("drive", self.run_dir, "--decide", recovered["decision"]["id"],
                                         "enumerate").returncode, 0)

    def test_changed_registered_inputs_expire_pending_choice_at_every_entry(self):
        for entry in ("status", "next", "decide"):
            with self.subTest(entry=entry):
                self.run_dir = self.root / f"run-{entry}"
                self.path = self.run_dir / "state.json"
                evidence, decision_id, _ = self.partial_consultation()
                evidence.write_text(evidence.read_text() + "\n")
                if entry == "status":
                    status, _ = self.cli("status")
                    self.assertEqual(status["status"], "active")
                    self.assertTrue(status["latest"]["needs_recheck"])
                elif entry == "next":
                    next_packet, _ = self.cli("next")
                    self.assertNotIn("decision", next_packet)
                    self.assertTrue(next_packet["previous"][-1]["check"]["needs_recheck"])
                refused = self.command("drive", self.run_dir, "--decide", decision_id, "enumerate")
                self.assertNotEqual(refused.returncode, 0)
                self.assertEqual(len(json.loads(self.path.read_bytes())["history"]), 1)
                self.assertNotIn("operator_decision", self.cli("next")[0])

    def test_only_an_identical_recheck_preserves_the_pending_choice(self):
        evidence, decision_id, stderr = self.partial_consultation(registered=False)
        self.assertIn("2 of 4 sample values are positive.", stderr)
        self.assertIn("state.json, attempt 1", stderr)
        self.cli("recheck")
        self.assertEqual(self.cli("status")[0]["decision"]["id"], decision_id)

        check = dict(status="partial", detail="Recounted the same subset.",
                     verified_claim="1 of 4 sample values is positive.")
        evidence.write_text(json.dumps(check))
        _, stderr = self.cli("recheck")
        self.assertIn(check["verified_claim"], stderr)
        self.assertIn("state.json, recheck 2", stderr)
        self.assertNotEqual(self.command("drive", self.run_dir, "--decide", decision_id, "enumerate").returncode, 0)
        next_packet, _ = self.cli("next")
        self.assertEqual(next_packet["previous"][-1]["check"]["verified_claim"], check["verified_claim"])
        self.assertNotIn("operator_decision", next_packet)

    def test_revised_scientific_terms_expire_a_choice(self):
        sample = self.root / "sample"
        sample.write_text("fixed measurement")
        outcome = self.root / "verdict.json"
        checker = "from pathlib import Path; print(Path('verdict.json').read_text())"
        for field in ("assumptions", "progress_metric", "feasible", "detail"):
            with self.subTest(field=field):
                self.run_dir = self.root / field
                self.path = self.run_dir / "state.json"
                metric = dict(name="loss", scope="sample", direction="min",
                              value=dict(numerator=1, denominator=2))
                baseline = dict(status="conditional", detail="The subsidized tariff applies.", verified_claim="Bound found.",
                                assumptions={"mode": 1}, progress_metric=metric, feasible=True)
                outcome.write_text(json.dumps(baseline))
                self.start("consult", verifier=[sys.executable, "-c", checker], evidence_files=[sample.name])
                packet, _ = self.cli("next")
                reply = self.reply(packet, certificate={}, decision=DECISION)
                handoff, _ = self.cli("submit", "-", payload=reply)
                decision_id = handoff["decision"]["id"]
                equivalent = dict(baseline, progress_metric=dict(metric, value=dict(numerator=2, denominator=4)))
                outcome.write_text(json.dumps(equivalent))
                self.assertEqual(self.cli("recheck")[0]["progress_metric"], equivalent["progress_metric"])
                self.assertEqual(self.cli("status")[0]["decision"]["id"], decision_id)
                if field == "progress_metric":
                    self.cli("drive", "--decide", decision_id, "reduce")
                revised = dict(assumptions={"mode": True}, feasible=False, detail="The standard tariff applies.",
                               progress_metric=dict(metric, value=dict(numerator=1, denominator=3)))
                outcome.write_text(json.dumps(dict(equivalent, **{field: revised[field]})))
                self.cli("recheck", "--attempt", "1")
                self.assertEqual(self.cli("status")[0]["status"], "active")
                refused = self.command("drive", self.run_dir, "--decide", decision_id, "reduce")
                self.assertNotEqual(refused.returncode, 0)
                self.assertNotIn("operator_decision", self.cli("next")[0])

    def test_configuration_change_expires_pending_choice(self):
        _, decision_id, _ = self.partial_consultation()
        self.assertEqual(self.cli("equip", "--config", self.config)[0]["status"], "awaiting_decision")
        self.config.write_text(json.dumps(dict(json.loads(self.config.read_bytes()),verifier_scope="claim")))
        self.assertEqual(self.cli("equip", "--config", self.config)[0]["status"], "active")
        self.assertNotEqual(self.command("drive", self.run_dir, "--decide", decision_id, "enumerate").returncode, 0)
        packet, _ = self.cli("next")
        self.assertEqual(packet["previous"][-1]["check"]["status"], "unresolved")

    def test_choice_saved_before_next_attempt_cannot_survive_evidence_drift(self):
        evidence, decision_id, _ = self.partial_consultation()
        chosen, _ = self.cli("drive", "--decide", decision_id, "enumerate")
        self.assertIn("operator_decision", chosen)
        (self.root / "checker-unavailable").touch()
        reply = self.reply(chosen, certificate={})
        interrupted = self.command("submit", self.run_dir, "-", payload=reply)
        self.assertNotEqual(interrupted.returncode, 0)
        self.assertTrue((self.run_dir / "response.json").exists())
        evidence.write_text(evidence.read_text() + "\n")
        refused = self.command("submit", self.run_dir, "-", payload=reply)
        self.assertNotEqual(refused.returncode, 0)
        self.assertFalse((self.run_dir / "response.json").exists())
        self.assertNotEqual(self.command("drive", self.run_dir, "--decide", decision_id, "enumerate").returncode, 0)
        replacement, _ = self.cli("next")
        self.assertNotEqual(replacement["request_id"], chosen["request_id"])
        self.assertNotIn("operator_decision", replacement)
        self.assertEqual(len(json.loads(self.path.read_bytes())["history"]), 1)

    def test_terminal_results_and_updates_stay_separate_from_learning(self):
        for mode, verified in (("autonomous", True), ("updates", True), ("consult", True), ("consult", False)):
            with self.subTest(mode=mode, verified=verified):
                self.run_dir = self.root / f"{mode}-{verified}"
                self.path = self.run_dir / "state.json"
                check = {"status": "verified" if verified else "unresolved", "detail": "Checked."}
                self.start(None if mode == "autonomous" else mode, steps=1,
                           verifier=[sys.executable, "-c", f"print({json.dumps(check)!r})"])
                request, _ = self.cli("next")
                result, stderr = self.cli("submit", "-", payload=self.reply(request, decision=DECISION))
                self.assertEqual(result["status"], check["status"])
                self.assertEqual(self.cli("status")[0]["status"], "verified" if verified else "exhausted")
                self.assertNotIn("pending_decision", json.loads(self.path.read_bytes()))
                self.assertNotIn("learning", request)
                if mode == "autonomous":
                    self.assertEqual(stderr, "")
                else:
                    self.assertIn("assessment verified" if verified else "attempt budget exhausted", stderr)
                    self.assertNotIn("Lesson", stderr)


if __name__ == "__main__":
    unittest.main()
