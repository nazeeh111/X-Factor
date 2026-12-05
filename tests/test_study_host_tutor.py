"""Replay the real Study HTTP handler and generic tutor transport."""

import fcntl
import html
import json
import re
import runpy
import sys
import threading
import time
import unittest
from unittest.mock import patch

import test_study as desk
from integrations import study_host_tutor, study_lessons, study_tutor


PEER = """
import json
import sys
import time

if sys.argv[1] == "premature":
    sys.exit()
packet = json.load(sys.stdin)
if sys.argv[1] == "malformed":
    print("{cut off")
    sys.exit()
if sys.argv[1] == "slow":
    time.sleep(60)
if sys.argv[1] == "large":
    sys.stdout.write("o" * 100000)
    sys.exit()
json.dump({
    "evidence_version": packet["evidence_version"] if sys.argv[1] != "wrong" else "stale",
    "certificate_pointer": packet["certificate_pointer"] if sys.argv[1] != "wrong_field" else "/route",
    "explanation": packet["question"] + " <script>plain text</script>",
    "check_question": "What does the selected field show?",
}, sys.stdout)
"""


class HostTutor(unittest.TestCase):
    setUp = desk.Study.setUp
    page = desk.Study.page
    submit = desk.Study.submit

    def configure(self, mode="valid"):
        self.web.server.desk.tutor_command = [sys.executable, "-c", PEER, mode]

    def compare(self):
        self.assertNotIn("Ask the configured tutor", self.page("study/2"))
        self.submit("study/2", "answer/2", answer="Case details I don't want to share.", tutor="yes")
        return self.page("study/2")

    def preview(self, comparison, question="Can I shift every label by the same amount?", pointer="/labels"):
        request = dict(desk.Form(comparison).values, question=question, pointer=pointer)
        code, _, body = self.web.exchange("tutor/2", request)
        self.assertEqual(code, 200, body)
        fields = dict(desk.Form(body).values, question=question)
        return body, fields

    def test_opt_in_preview_reply_and_privacy(self):
        state = self.state.read_bytes()
        comparison = self.compare()
        self.assertNotIn("Ask the configured tutor", comparison)
        self.configure()
        comparison = self.page("study/2")
        self.assertIn("Ask the configured tutor", comparison)
        with patch.object(study_host_tutor, "reply", wraps=study_host_tutor.reply) as calls:
            preview, form = self.preview(comparison)
            calls.assert_not_called()
            payload = json.loads(html.unescape(re.search(r'<pre class="answer">(.*?)</pre>', preview, re.S)[1]))
            self.assertEqual(payload["certificate_pointer"], "/labels")
            self.assertEqual(payload["certificate_value"]["T"], 7)
            self.assertNotIn("Case details", preview)
            self.assertNotIn("127.0.0.1", preview)
            self.assertEqual(self.web.exchange("tutor/2", dict(form, question="Edited"))[0], 409)
            calls.assert_not_called()
            _, form = self.preview(comparison)
            code, _, reply = self.web.exchange("tutor/2", form)
            self.assertEqual(code, 200, reply)
            self.assertEqual(calls.call_count, 1)
            self.assertIn("Can I shift every label by the same amount?", reply)
            self.assertIn("&lt;script&gt;plain text&lt;/script&gt;", reply)
            href = html.unescape(re.search(r'href="(source/2\?field=%2Flabels&amp;version=[^"]+)"', reply)[1])
            self.assertIn('<code>/labels</code>', self.page(href.split("#")[0]))
            self.assertEqual(self.web.exchange("tutor/2", form)[0], 409)
            self.assertEqual(calls.call_count, 1)
        self.assertNotIn("Tutor reply", self.page("study/2"))
        _, _, exported = self.web.exchange("export", {"download": "yes"})
        self.assertNotIn("shift every label", exported)
        self.assertEqual(state, self.state.read_bytes())
        self.assertFalse(self.private.exists())

    def test_bounded_failure_and_concurrent_navigation(self):
        self.configure()
        comparison = self.compare()
        for mode in ("wrong", "wrong_field", "large", "slow", "malformed", "premature"):
            with self.subTest(mode=mode), patch.object(study_host_tutor, "TIMEOUT", 0.3):
                self.configure(mode)
                _, form = self.preview(comparison)
                code, _, reply = self.web.exchange("tutor/2", form)
                self.assertEqual(code, 200)
                self.assertIn("The tutor could not reply", reply)
                self.assertIn("Show worked comparison", reply)

        called = threading.Event()
        resume = threading.Event()

        def tutor(*args):
            called.set()
            resume.wait(3)
            return None

        _, form = self.preview(comparison)
        results = []
        with patch.object(study_host_tutor, "reply", side_effect=tutor):
            worker = threading.Thread(target=lambda: results.append(self.web.exchange("tutor/2", form)))
            worker.start()
            self.addCleanup(worker.join, 3)
            self.addCleanup(resume.set)
            self.assertTrue(called.wait(2))
            self.submit("study/2", "reflect/2", rating="ready")
            resume.set()
            worker.join(3)
        self.assertEqual(results[0][0], 409)
        self.assertIn("This exercise has changed", results[0][2])

    def test_deadline_stops_a_spawned_tutor_worker(self):
        self.configure()
        comparison = self.compare()
        lease = self.run.parent / "tutor-worker"
        worker = (
            "import fcntl,sys,time; f=open(sys.argv[1],'w'); fcntl.flock(f,fcntl.LOCK_EX); "
            "f.write('ready'); f.flush(); time.sleep(30)"
        )
        parent = (
            "import subprocess,sys,time; sys.stdin.buffer.read(); "
            "subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2]]); time.sleep(30)"
        )
        self.web.server.desk.tutor_command = [sys.executable, "-c", parent, worker, lease]
        _, form = self.preview(comparison)
        with patch.object(study_host_tutor, "TIMEOUT", 0.8):
            code, _, body = self.web.exchange("tutor/2", form)
        self.assertEqual(code, 200)
        self.assertIn("The tutor could not reply", body)
        with lease.open() as worker_file:
            self.assertEqual(worker_file.read(), "ready")
            for _ in range(20):
                try:
                    fcntl.flock(worker_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    time.sleep(0.02)
            else:
                self.fail("The tutor worker remained active after the deadline.")

    def test_conditional_assumptions_are_shared_exactly_or_tutoring_is_withheld(self):
        card = study_lessons.catalog(self.run)[1]["2"]
        card["finding"]["status"] = "conditional"
        form = {"question": "What changes outside this regime?", "pointer": "/labels"}
        self.assertEqual(study_host_tutor.fields(card), ())
        with self.assertRaises(ValueError):
            study_host_tutor.packet(card, form, study_lessons.certificate_value)
        assumptions = {"only_if": ["The route begins at S", "The six edge costs stay fixed"]}
        card["finding"]["assumptions"] = assumptions
        data, payload = study_host_tutor.packet(card, form, study_lessons.certificate_value)
        self.assertEqual(data["checked_status"], "conditional")
        self.assertEqual(json.loads(payload)["checked_assumptions"], assumptions)

    def test_tutor_drafts_recover_privately_and_success_consumes_the_current_draft(self):
        question = "Can I shift every label by the same amount?"
        self.configure()
        comparison = self.compare()
        self.assertEqual(self.web.exchange("save", {"consent": "yes", "persist_drafts": "yes"})[0], 303)
        autosave = dict(desk.Form(comparison).values, answer=question, number="/route")
        self.assertEqual(self.web.exchange("draft/2", autosave)[0], 200)
        self.web = desk.Transport(desk.study.Desk(self.run, lambda: self.now))
        self.configure()
        recovered = self.page("study/2")
        self.assertIn(question + "</textarea>", recovered)
        self.assertIn('name="pointer" list="tutor-fields" value="/route"', recovered)
        _, _, exported = self.web.exchange("export", {"download": "yes"})
        self.assertNotIn(question, exported)

        _, consent = self.preview(recovered, question, "/route")
        self.assertEqual(self.web.exchange("discard-drafts", {"confirm": "discard"})[0], 303)
        self.assertEqual(self.web.exchange("tutor/2", consent)[0], 409)
        cleared = self.page("study/2")
        self.assertNotIn(question, cleared)
        autosave = dict(desk.Form(cleared).values, answer=question, number="/labels")
        self.assertEqual(self.web.exchange("draft/2", autosave)[0], 200)
        recovered = self.page("study/2")
        self.assertIn('name="pointer" list="tutor-fields" value="/labels"', recovered)
        _, consent = self.preview(recovered, question)
        code, _, body = self.web.exchange("tutor/2", consent)
        self.assertEqual(code, 200)
        self.assertIn("Tutor reply", body)
        self.assertNotIn(question + "</textarea>", body)
        replay = dict(desk.Form(recovered).values, answer=question, number="/labels")
        self.assertEqual(self.web.exchange("draft/2", replay)[0], 409)
        self.assertNotIn(question, self.page("study/2"))
        self.assertEqual(self.web.exchange("erase", {"confirm": "erase"})[0], 303)
        self.assertFalse((self.private / "study/session.json").exists())

    def test_nested_pointer_beyond_suggestions_with_exact_link_and_size_bounds(self):
        self.configure()
        self.compare()
        catalog = study_lessons.catalog(self.run)
        card = catalog[1]["2"]
        card["certificate"] = {str(index): index for index in range(24)}
        card["certificate"]["batch/late~key"] = {"large": "x" * 13000, "samples": [42]}
        pointer = "/batch~1late~0key/samples/0"
        with patch.object(study_lessons, "catalog", return_value=catalog):
            comparison = self.page("study/2")
            self.assertNotIn('value="/batch~1late~0key"', comparison)
            for invalid in ("$", "/batch~1late~0key", "/unknown", "/batch~2late", "/x" * 17, "/" + "x" * 256):
                request = dict(desk.Form(comparison).values, question="What do we know?", pointer=invalid)
                self.assertEqual(self.web.exchange("tutor/2", request)[0], 409, invalid)
            preview, consent = self.preview(comparison, "What did this sample measure?", pointer)
            self.assertIn('&quot;certificate_value&quot;: 42', preview)
            self.assertNotIn("x" * 50, preview)
            code, _, body = self.web.exchange("tutor/2", consent)
            self.assertEqual(code, 200)
            self.assertIn("Inspect certificate field " + pointer, body)
            source = self.page("source/2?field=%2Fbatch~1late~0key%2Fsamples%2F0&version=" + card["version"])
            self.assertIn(f"<code>{pointer}</code><pre>42</pre>", source)

    def test_scalar_certificate_root_links_to_the_exact_value(self):
        self.configure()
        self.compare()
        catalog = study_lessons.catalog(self.run)
        card = catalog[1]["2"]
        card["certificate"] = 7
        with patch.object(study_lessons, "catalog", return_value=catalog):
            comparison = self.page("study/2")
            self.assertIn('<option value="$"></option>', comparison)
            preview, consent = self.preview(comparison, "What does the value represent?", "$")
            self.assertIn('&quot;certificate_pointer&quot;: &quot;&quot;', preview)
            self.assertIn('&quot;certificate_value&quot;: 7', preview)
            code, _, body = self.web.exchange("tutor/2", consent)
            self.assertEqual(code, 200)
            self.assertIn("Inspect certificate field $", body)
            source = self.page("source/2?field=&version=" + card["version"])
            self.assertIn("<code>$</code><pre>7</pre>", source)

    def test_three_held_out_questions_reach_model_authored_replies(self):
        probe = desk.ROOT / "evaluation" / "learning-practice" / "host_tutor_probe.py"
        cases = runpy.run_path(str(probe))["CASES"]
        comparison = self.compare()
        self.web.server.desk.tutor_command = [sys.executable, probe]
        for question, (pointer, _, explanation, check_question) in cases.items():
            with self.subTest(question=question):
                self.assertIsNone(study_tutor.select(study_tutor.ROUTE_PROMPTS, question))
                self.assertNotIn(html.escape(explanation), comparison)
                _, form = self.preview(self.page("study/2"), question, pointer)
                code, _, reply = self.web.exchange("tutor/2", form)
                self.assertEqual(code, 200)
                self.assertIn(html.escape(explanation), reply)
                self.assertIn(html.escape(check_question), reply)

    def test_learners_reasoning_receives_a_second_evidence_bound_reply_with_fresh_consent(self):
        probe = desk.ROOT / "evaluation" / "learning-practice" / "host_tutor_probe.py"
        examples = runpy.run_path(str(probe))
        self.web.server.desk.tutor_command = [sys.executable, probe]
        initial = next(iter(examples["CASES"]))
        _, first = self.preview(self.compare(), initial)
        _, _, reply = self.web.exchange("tutor/2", first)
        self.assertIn('id="answer-tutor-check"', reply)
        self.assertEqual(self.web.exchange("tutor/2", first)[0], 409)
        browser_lines = examples["FOLLOWUP_QUESTION"].replace("\n", "\r\n")
        preview, second = self.preview(self.page("study/2"), browser_lines)
        self.assertIn(examples["FOLLOWUP_ANSWER"], preview)
        self.assertNotIn(examples["CASES"][initial][2], html.unescape(preview))
        self.assertNotEqual(first["send"], second["send"])
        code, _, corrected = self.web.exchange("tutor/2", second)
        self.assertEqual(code, 200)
        self.assertIn(html.escape(examples["FOLLOWUP_REPLY"][2]), corrected)
