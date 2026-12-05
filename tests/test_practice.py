import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "plug-in"
CERTIFICATE = {"cost": 7, "route": ["S", "A", "B", "T"], "labels": {"S": 0, "A": 2, "B": 3, "T": 7}}
CONCEPT = "A matching lower bound from edge-by-edge inequalities"
MISCONCEPTION = "I think seeing a route that costs eight is enough to prove eight is the minimum."
CORRECTION = "The proposed route costs eight. Its lower-bound label fails on B to T, where 8 - 3 exceeds 4."
REPAIR = "Only consider B to T. Which inequality should its two labels and edge cost satisfy?"
TRANSFER = (
    "A parcel goes from receiving to dispatch. The connections and costs are receiving to sorting 3, "
    "receiving to loading 8, sorting to loading 2, sorting to dispatch 10, loading to dispatch 4, "
    "and loading to sorting 2. Which route costs least? Explain how someone could check your result "
    "without listing all possible routes."
)
TRANSFER_ANSWER = (
    "Receiving, sorting, loading, dispatch costs nine. Give the stations marks 0, 3, 5, 9 in that order. "
    "On each connection the increase in the marks is at most the charge. The increases along any route "
    "add to nine, so every route costs at least nine."
)


class Practice(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def cli(self, program, *args, payload=None, succeeds=True):
        result = subprocess.run(
            [sys.executable, ROOT / program, *args],
            input=json.dumps(payload) if payload is not None else "",
            text=True, capture_output=True,
        )
        if not succeeds:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def setup_run(self, name, certificate, edges=None, schedule="off", *, scope=None):
        work = self.folder / name
        work.mkdir()
        for name in ("check.py", "objective.txt", "network.json"):
            shutil.copyfile(EXAMPLE / name, work / name)
        if edges is not None:
            (work / "network.json").write_text(json.dumps(edges))
        config = work / "config.json"
        settings = {"verifier": [sys.executable, "check.py"],
                    "evidence_files": ["network.json", "objective.txt", "check.py"]}
        if scope:
            settings["verifier_scope"] = scope
        config.write_text(json.dumps(settings))
        run = work / "run"
        self.cli("xfactor.py", "start", "--run", run, "--config", config,
                 "--goal-file", work / "objective.txt", "--learning", schedule)
        request = json.loads(self.cli("xfactor.py", "next", run))
        reply = {"request_id": request["request_id"], "strategy": "Construct a feasible route and edge labels.",
                 "claim": "The certificates give the minimum."}
        if certificate is not None:
            reply["certificate"] = certificate
        result = json.loads(self.cli("xfactor.py", "submit", run, "-", payload=reply))
        self.assertEqual(result["status"], "verified" if certificate else "unresolved")
        return run, request["request_id"]

    def practice(self, run, *args, payload=None, succeeds=True):
        output = self.cli("integrations/passes.py", "practice", run, *args, payload=payload, succeeds=succeeds)
        return json.loads(output) if succeeds else output

    def enter(self, run, action, packet, **fields):
        return self.practice(run, action, "-", payload=dict(question_id=packet["question_id"], **fields))

    def exercise(self, run, draft, question, rubric):
        transfer = draft["stage"] == "transfer"
        quiz = self.enter(run, "--exercise", draft, concept=CONCEPT, question=question, rubric=rubric,
                          intuition="" if transfer else "Route certificates establish the cost in two steps.")
        self.assertEqual(set(quiz), {"audience", "status", "stage", "question_id", "intuition", "question"})
        self.assertEqual(quiz, self.practice(run))
        self.assertEqual(quiz["question"], question)
        return quiz

    def try_certificate(self, run, candidate):
        alternative = run.parent / "alternative.json"
        alternative.write_text(json.dumps(candidate))
        return self.cli("integrations/passes.py", "lesson", run, "--try-certificate", alternative)

    def test_practice_follows_its_finding_while_research_advances(self):
        for legacy in (False, True):
            with self.subTest(legacy=legacy):
                run, _ = self.setup_run(f"open-{legacy}", CERTIFICATE, scope="claim")
                draft = self.practice(run, "--start-local")
                quiz = self.exercise(run, draft, "Explain the bounds.", "Both bounds must match.")
                private = run / ".learner-practice" / "session.json"
                if legacy:
                    old = json.loads(private.read_text())
                    old.pop("attempt")
                    private.write_text(json.dumps(old))

                pending = json.loads(self.cli("xfactor.py", "next", run))
                wrong = {"request_id": pending["request_id"], "strategy": "Try a longer route",
                         "claim": "Test a different bound", "certificate": {}}
                later = json.loads(self.cli("xfactor.py", "submit", run, "-", payload=wrong))
                self.assertEqual(later["status"], "unresolved")
                committed = (run / "state.json").read_bytes()
                tutor = self.enter(run, "--answer", quiz, response="The bounds match.", uncertain=False)
                self.assertEqual(tutor["evidence"], draft["evidence"])
                self.assertEqual(tutor, self.practice(run, "--handoff"))
                self.assertEqual(json.loads(private.read_text())["attempt"], 1)
                self.assertEqual((run / "state.json").read_bytes(), committed)

                self.practice(run, "--forget")
                self.assertIn("Practice needs", self.practice(run, "--start-local", "--attempt", "2",
                                                              succeeds=False))
                restarted = self.practice(run, "--start-local", "--attempt", "1")
                self.assertEqual(restarted["evidence"]["attempt"], 1)
                (run.parent / "network.json").write_text("[]")
                self.assertIn("needs rechecking", self.practice(run, "--handoff", succeeds=False))

    def test_superseding_recheck_withdraws_an_in_progress_lesson(self):
        run, _ = self.setup_run("withdrawn", CERTIFICATE, scope="claim")
        self.practice(run, "--start-local", "--attempt", "1")
        data = run.parent / "network.json"
        original = data.read_bytes()
        edges = json.loads(original)
        edges[0][-1] += 1
        data.write_text(json.dumps(edges))
        rechecked = json.loads(self.cli("xfactor.py", "recheck", run))
        self.assertEqual(rechecked["status"], "unresolved")
        data.write_bytes(original)
        self.assertIn("Practice needs", self.practice(run, "--handoff", succeeds=False))

    def test_misconception_repair_then_fresh_checked_transfer_and_private_resume(self):
        run, _ = self.setup_run("original", CERTIFICATE)
        state = run / "state.json"
        before = state.read_bytes()
        self.assertEqual(self.practice(run)["status"], "inactive")
        self.assertFalse((run / ".learner-practice").exists())
        draft = self.practice(run, "--start-local")
        self.assertEqual(draft["evidence"]["finding"]["verified_claim"], "The minimum total route cost from S to T is 7.")
        self.assertEqual(draft["evidence"]["certificate"], CERTIFICATE)
        quiz = self.exercise(run, draft, "A candidate uses S → A → T with cost eight. Do its labels prove optimality?",
                             "At B → T, compare T - B with four and explain why a route alone gives only an upper bound.")
        assessment = self.enter(run, "--answer", quiz, response=MISCONCEPTION, uncertain=False)
        self.assertEqual(assessment, self.practice(run, "--handoff"))
        self.assertEqual(assessment["learner"]["response"], MISCONCEPTION)
        self.assertEqual(self.practice(run)["status"], "awaiting_feedback")
        self.assertNotIn(MISCONCEPTION, json.dumps(self.practice(run)))
        incorrect = {"cost": 8, "route": ["S", "A", "T"], "labels": {"S": 0, "A": 2, "B": 3, "T": 8}}
        self.assertIn("Labels violate the edge bound for B → T.", self.try_certificate(run, incorrect))

        notebook = run.parent / "notebook.html"
        self.cli("integrations/notebook.py", run, "--output", notebook)
        for output in (
            self.cli("xfactor.py", "report", run), self.cli("integrations/passes.py", "review", run),
            self.cli("integrations/manuscript.py", run), self.cli("integrations/passes.py", "learn", run),
            notebook.read_text(),
        ):
            self.assertNotIn(MISCONCEPTION, output)
        self.assertIn(MISCONCEPTION, (run / ".learner-practice" / "session.json").read_text())
        self.assertEqual((run / ".learner-practice").stat().st_mode & 0o077, 0)

        feedback = self.enter(run, "--feedback", assessment, decision="repair",
                              feedback=CORRECTION, focus="Check a single edge inequality.")
        self.assertEqual((feedback["feedback"], feedback["next_stage"]), (CORRECTION, "repair"))
        repair = self.practice(run, "--continue")
        self.assertEqual(repair["previous"]["focus"], "Check a single edge inequality.")
        quiz2 = self.exercise(run, repair, REPAIR, "The difference from B to T is at most its edge cost of four.")
        self.assertIn("question_id", self.practice(run, "--answer", "-", succeeds=False,
                                                  payload=dict(question_id=quiz["question_id"], response="Four", uncertain=False)))
        assessment = self.enter(run, "--answer", quiz2, response="The label at T minus the label at B is at most four.",
                                uncertain=False)
        self.enter(run, "--feedback", assessment, decision="ready",
                   feedback="That is the inequality the checker applies.", focus=CONCEPT)
        transfer = self.practice(run, "--continue")
        quiz3 = self.exercise(run, transfer, TRANSFER, "Exhibit a nine-cost route and marks establishing a lower bound.")
        self.assertEqual(quiz3["stage"], "transfer")
        self.assertEqual(quiz3["intuition"], "")
        assessment = self.enter(run, "--answer", quiz3, response=TRANSFER_ANSWER, uncertain=False)

        new_certificate = {"cost": 9, "route": ["S", "A", "B", "T"], "labels": {"S": 0, "A": 3, "B": 5, "T": 9}}
        edges = [["S", "A", 3], ["S", "B", 8], ["A", "B", 2], ["A", "T", 10], ["B", "T", 4], ["B", "A", 2]]
        fresh, _ = self.setup_run("transfer", new_certificate, edges)
        self.assertEqual(self.practice(fresh)["status"], "inactive")
        self.assertIn("Alternative certificate** — verified", self.try_certificate(fresh, new_certificate))
        self.assertEqual(self.enter(run, "--feedback", assessment, decision="ready", focus=CONCEPT,
                                    feedback="Your route and marks passed the checker on the new network.")["next_stage"],
                         "complete")
        self.assertEqual(self.practice(run, "--continue")["status"], "complete")
        self.assertEqual(state.read_bytes(), before)

    def test_uncertainty_routes_to_prerequisite_and_drift_blocks_existing_answers(self):
        for schedule in ("off", "throughout", "end", "both"):
            with self.subTest(schedule=schedule):
                run, _ = self.setup_run(schedule, CERTIFICATE, schedule=schedule)
                draft = self.practice(run, "--start-local")
                quiz = self.exercise(run, draft, REPAIR, "Labels may differ by at most four in the forward direction.")
                assessment = self.enter(run, "--answer", quiz, response="", uncertain=True)
                self.assertNotIn("clarify_reply", assessment)
                self.practice(run, "--clarify", "-", succeeds=False,
                              payload=dict(question_id=quiz["question_id"], question="Explain again?"))
                feedback = dict(question_id=assessment["question_id"], decision="ready",
                                feedback="Let's look at one edge together.", focus="Label differences")
                network = run.parent / "network.json"
                original = network.read_bytes()
                network.write_bytes(original + b"\n")
                self.assertIn("needs rechecking", self.practice(run, "--feedback", "-", payload=feedback, succeeds=False))
                self.assertIn("needs rechecking", self.practice(run, "--handoff", succeeds=False))
                network.write_bytes(original)
                self.assertEqual(self.practice(run, "--feedback", "-", payload=feedback)["next_stage"], "repair")
                self.assertEqual(json.loads((run / "state.json").read_text())["learning"], schedule)
                network.unlink()
                self.assertEqual(self.practice(run, "--forget")["status"], "inactive")
                self.assertFalse((run / ".learner-practice" / "session.json").exists())

    def test_one_diagnostic_followup_preserves_question_scope_on_resume(self):
        first = "I get seven from S via A and B to T."
        prompt = "What, if anything, rules out a cheaper unlisted route?"
        cases = (
            ("Every route costs at least seven because its edge inequalities sum to T's label minus S's.",
             "ready", "transfer"),
            ("Finding this route is enough. A cheaper one would have shown up first.", "repair", "repair"),
        )
        for reply, decision, stage in cases:
            with self.subTest(stage=stage):
                run, _ = self.setup_run(stage, CERTIFICATE)
                state = (run / "state.json").read_bytes()
                draft = self.practice(run, "--start-local")
                original = self.exercise(run, draft, "How do we know the minimum?", CONCEPT)
                packet = self.enter(run, "--answer", original, response=first, uncertain=False)
                self.assertIn("clarify_reply", packet)
                quiz = self.enter(run, "--clarify", packet, question=prompt)
                self.assertEqual(quiz, self.practice(run, "--handoff"))
                self.assertEqual(quiz, self.practice(run))
                self.assertEqual((quiz["question"], quiz["intuition"]), (prompt, ""))
                self.assertNotEqual(quiz["question_id"], original["question_id"])
                self.assertNotIn(first, json.dumps(quiz))
                self.assertNotIn(CONCEPT, json.dumps(quiz))
                self.practice(run, "--feedback", "-", succeeds=False, payload=dict(
                    question_id=original["question_id"], decision="ready", feedback="Too early", focus=CONCEPT))
                self.practice(run, "--answer", "-", succeeds=False, payload=dict(
                    question_id=original["question_id"], response=reply, uncertain=False))
                assessed = self.enter(run, "--answer", quiz, response=reply, uncertain=False)
                self.assertEqual(assessed, self.practice(run, "--handoff"))
                self.assertEqual(assessed["exercise"]["question"], original["question"])
                self.assertEqual(assessed["clarification"], dict(
                    original_question_id=original["question_id"], original_answer=packet["learner"], question=prompt))
                self.assertEqual(assessed["learner"]["response"], reply)
                self.assertEqual(assessed["evidence"]["record"], draft["evidence"]["record"])
                self.assertNotIn("clarify_reply", assessed)
                self.practice(run, "--clarify", "-", succeeds=False,
                              payload=dict(question_id=quiz["question_id"], question=prompt))
                public = self.enter(run, "--feedback", assessed, decision=decision,
                                    feedback=("Summing all edge bounds proves the lower bound." if decision == "ready"
                                              else "The cost of one route only bounds the minimum from above."),
                                    focus=CONCEPT)
                self.assertEqual(public, self.practice(run))
                self.assertEqual(public["next_stage"], stage)
                self.assertEqual(self.practice(run, "--continue")["stage"], stage)
                saved = (run / ".learner-practice" / "session.json").read_text()
                for discarded in (first, reply, prompt):
                    self.assertNotIn(discarded, saved)
                self.assertEqual((run / "state.json").read_bytes(), state)

    def interrupt_answer(self, run, quiz, response):
        hook = self.folder / "fault-hook"
        hook.mkdir(exist_ok=True)
        (hook / "sitecustomize.py").write_text(textwrap.dedent("""\
            import os
            from pathlib import Path

            replace = os.replace

            def interrupt(source, destination, **kwargs):
                if Path(destination).name == "session.json":
                    os._exit(87)
                return replace(source, destination, **kwargs)

            os.replace = interrupt
            """))
        result = subprocess.run(
            [sys.executable, ROOT / "integrations/passes.py", "practice", run, "--answer", "-"],
            input=json.dumps(dict(question_id=quiz["question_id"], response=response, uncertain=False)),
            text=True, capture_output=True, env={**os.environ, "PYTHONPATH": str(hook)}, timeout=10,
        )
        self.assertEqual(result.returncode, 87, result.stderr)

    def test_interrupted_answer_can_resume_and_forget_removes_both_staging_formats(self):
        run, _ = self.setup_run("interrupted", CERTIFICATE)
        draft = self.practice(run, "--start-local")
        quiz = self.exercise(run, draft, REPAIR, "The forward label difference must be at most four.")
        private = run / ".learner-practice"
        session = private / "session.json"
        staged = private / "session.pending.json"
        response = "Private learner response staged but never committed"
        committed = session.read_bytes()
        self.interrupt_answer(run, quiz, response)
        self.assertIn(response, staged.read_text())
        self.assertEqual(session.read_bytes(), committed)
        self.assertEqual(self.practice(run, "--handoff"), quiz)
        self.assertFalse(staged.exists())

        self.interrupt_answer(run, quiz, response)
        with tempfile.NamedTemporaryFile(dir=private, mode="w", delete=False) as legacy:
            legacy.write(response)
        self.assertEqual(self.practice(run, "--forget")["status"], "inactive")
        self.assertEqual({p.name for p in private.iterdir()}, {".lock"})

    def test_forget_uses_the_private_lock_and_preserves_unrelated_files(self):
        run, _ = self.setup_run("locked", CERTIFICATE)
        self.practice(run, "--start-local")
        private = run / ".learner-practice"
        external = self.folder / "unrelated-file"
        external.write_text("External data")
        legacy_link = private / "tmp_1234567"
        legacy_link.symlink_to(external)
        unrelated = private / "additional-file.txt"
        unrelated.write_text("Unrelated local file")
        staged = private / "session.pending.json"
        staged.symlink_to(external)
        session = private / "session.json"
        session.unlink()
        session.symlink_to(external)
        self.practice(run, "--handoff", succeeds=False)
        staged.symlink_to(external)

        hook = self.folder / "lock-hook"
        hook.mkdir()
        attempted = self.folder / "lock-attempted"
        (hook / "sitecustomize.py").write_text(textwrap.dedent("""\
            import fcntl
            import os
            from pathlib import Path

            acquire = fcntl.flock

            def observe(fd, operation):
                Path(os.environ["XF_TEST_LOCK_ATTEMPT"]).touch()
                return acquire(fd, operation)

            fcntl.flock = observe
            """))
        env = {**os.environ, "PYTHONPATH": str(hook), "XF_TEST_LOCK_ATTEMPT": str(attempted)}
        with (private / ".lock").open("r+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            command = [sys.executable, ROOT / "integrations/passes.py", "practice", run, "--forget"]
            with subprocess.Popen(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env) as forget:
                try:
                    deadline = time.monotonic() + 10
                    while not attempted.exists() and time.monotonic() < deadline and forget.poll() is None:
                        time.sleep(0.02)
                    self.assertTrue(attempted.exists())
                    self.assertIsNone(forget.poll())
                    self.assertTrue(session.is_symlink())
                    self.assertTrue(staged.is_symlink())
                finally:
                    fcntl.flock(lock, fcntl.LOCK_UN)
                    stdout, stderr = forget.communicate(timeout=10)
            self.assertEqual(forget.returncode, 0, stderr)
            self.assertEqual(json.loads(stdout)["status"], "inactive")
        self.assertFalse(session.is_symlink())
        self.assertFalse(staged.is_symlink())
        self.assertTrue(legacy_link.is_symlink())
        self.assertEqual(external.read_text(), "External data")
        self.assertEqual(unrelated.read_text(), "Unrelated local file")

        lock_path = private / ".lock"
        lock_path.unlink()
        lock_path.symlink_to(external)
        self.practice(run, "--forget", succeeds=False)
        self.assertTrue(lock_path.is_symlink())
        private.rename(private.with_name("moved-store"))
        private.symlink_to(private.with_name("moved-store"), target_is_directory=True)
        self.practice(run, "--forget", succeeds=False)
        self.assertEqual(external.read_text(), "External data")

    def test_practice_can_use_supplementary_evidence_with_an_open_objective(self):
        unresolved, request_id = self.setup_run("open", None)
        self.assertIn("current verified", self.practice(unresolved, "--start-local", succeeds=False))
        proof = unresolved.parent / "proof.json"
        proof.write_text(json.dumps({"request_id": request_id, "certificate": CERTIFICATE}))
        receipt = json.loads(self.cli("xfactor.py", "check-claim", unresolved, "--attempt", "1",
                                      "--config", unresolved.parent / "config.json", "--certificate", proof))
        state = (unresolved / "state.json").read_bytes()
        draft = self.practice(unresolved, "--start-local", "--claim", Path(receipt["source"]).stem)
        self.assertEqual(draft["evidence"]["scope"], "supplementary claim")
        self.assertEqual(draft["evidence"]["certificate"], CERTIFICATE)
        self.assertEqual((unresolved / "state.json").read_bytes(), state)
        quiz = self.exercise(unresolved, draft, REPAIR, "The forward label difference must be at most four.")
        pending = json.loads(self.cli("xfactor.py", "next", unresolved))
        self.assertEqual(self.practice(unresolved), quiz)
        result = json.loads(self.cli("xfactor.py", "submit", unresolved, "-", payload={
            "request_id": pending["request_id"], "claim": "The minimum is seven.",
            "strategy": "Use the route and certify the bound.", "certificate": CERTIFICATE,
        }))
        self.assertEqual(result["status"], "verified")
        self.assertEqual(self.practice(unresolved), quiz)


if __name__ == "__main__":
    unittest.main()
