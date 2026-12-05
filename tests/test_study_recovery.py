"""Check repeat planning and draft recovery through real study HTTP forms."""

import json
import subprocess
import sys
import unittest

import test_study
from test_study import DAY, ROOT, Form, Transport
from integrations import study


class StudyRecovery(unittest.TestCase):
    setUp = test_study.Study.setUp
    page = test_study.Study.page
    submit = test_study.Study.submit
    finding = "study/2"

    def complete_transfer(self):
        for stage, fields in (
            ("teachback", {}),
            ("recall", {}),
            ("transfer", {"number": "10"}),
        ):
            self.assertEqual(Form(self.page(self.finding)).values["stage"], stage)
            self.submit(self.finding, "answer/2", answer="A solution meets the bound.", **fields)
            self.submit(self.finding, "reflect/2", rating="ready")
            if stage == "teachback":
                self.now += DAY

    def test_recurrence_requires_opt_in_and_follows_successful_reflection(self):
        self.complete_transfer()
        self.assertIn("Schedule repeat practice", self.page(self.finding))
        self.assertNotIn("Repeat practice scheduled", self.page(self.finding))
        self.assertFalse(self.private.exists())
        stale = Form(self.page(self.finding)).values
        self.submit(self.finding, "schedule/2", days="3")
        self.assertEqual(self.web.exchange("schedule/2", dict(stale, days="7"))[0], 409)
        self.assertIn("This schedule lasts until the local server stops", self.page(self.finding))
        self.assertEqual(self.web.exchange("save", {"consent": "yes"})[0], 303)
        self.web = Transport(study.Desk(self.run, lambda: self.now))
        self.now += 3 * DAY - 1
        self.assertIn("Repeat practice scheduled", self.page(self.finding))
        self.now += 1
        repeat = self.page(self.finding)
        self.assertIn("different situation", repeat)
        self.assertNotIn(self.claim, repeat)
        self.assertNotIn(self.claim, self.page(""))
        self.submit(self.finding, "answer/2", answer="The bound applies to a matching lower estimate.")
        self.submit(self.finding, "reflect/2", rating="revisit")
        self.assertIn("Repeat practice due", self.page(self.finding))
        self.submit(self.finding, "answer/2", answer="Another graph needs the same edge condition.")
        self.submit(self.finding, "reflect/2", rating="ready")
        self.assertIn("Repeat practice scheduled", self.page(self.finding))
        self.now += 3 * DAY
        self.assertIn("Repeat practice due", self.page(self.finding))
        self.submit(self.finding, "schedule/2", days="14")
        self.assertIn("Repeat practice scheduled", self.page(self.finding))
        status, _, body = self.web.exchange("export", {"download": "yes"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["practice_plans"]["2"]["due"], self.now + 14 * DAY)
        self.submit(self.finding, "cancel/2")
        self.assertIn("Practice complete", self.page(self.finding))

    def test_draft_recovery_invalid_submission_concurrency_and_privacy(self):
        self.complete_transfer()
        self.submit(self.finding, "schedule/2", days="3")
        self.now += 3 * DAY
        blank = Form(self.page(self.finding)).values
        draft = "private <draft> & unfinished"
        status, _, body = self.web.exchange("draft/2", dict(blank, answer=draft))
        self.assertEqual(status, 200, body)
        self.assertEqual(self.web.exchange("draft/2", dict(blank, answer="stale"))[0], 409)
        form = Form(self.page(self.finding)).values
        self.assertEqual(form["draft_revision"], json.loads(body)["revision"])
        self.assertIn("private &lt;draft&gt; &amp; unfinished", self.page(self.finding))
        self.assertEqual(self.web.exchange("answer/2", dict(form, answer=""))[0], 409)
        self.assertIn("Draft recovered", self.page(self.finding))
        self.assertNotIn("unfinished", self.page("history"))
        self.assertFalse(self.private.exists())
        self.assertEqual(self.web.exchange("save", {"consent": "yes"})[0], 303)
        other = Transport(study.Desk(self.run, lambda: self.now))
        self.assertNotIn("unfinished", other.exchange(self.finding)[2])
        self.assertEqual(self.web.exchange("draft-setting", {"enabled": "yes"})[0], 303)
        self.assertIn("unfinished", other.exchange(self.finding)[2])
        self.assertNotIn("unfinished", other.exchange("export", {"download": "yes"})[2])
        self.assertEqual(other.exchange("discard-drafts", {"confirm": "discard"})[0], 303)
        self.assertNotIn("unfinished", self.page(self.finding))
        self.assertEqual(self.web.exchange("draft/2", dict(form, answer=draft))[0], 409)
        current = Form(self.page(self.finding)).values
        self.assertEqual(self.web.exchange("draft/2", dict(current, answer=draft))[0], 200)
        self.submit(self.finding, "answer/2", answer="Final version")
        self.assertNotIn("unfinished", self.page("history"))
        self.assertNotIn("unfinished", (self.private / "study/session.json").read_text())
        self.assertEqual(self.web.exchange("erase", {"confirm": "erase"})[0], 303)
        self.assertFalse((self.private / "study/session.json").exists())
        self.assertIn("Teach it back", other.exchange(self.finding)[2])
        self.assertEqual(self.web.exchange("draft/2", dict(current, answer=draft))[0], 409)

    def test_tutor_revision_drafts_keep_each_focus_separate(self):
        self.submit(self.finding, "answer/2", answer="A feasible route proves the answer outright.", tutor="yes")
        guard = Form(self.page(self.finding)).values
        for focus, text in (("0", "Draft about the upper bound"), ("1", "Draft about the lower bound")):
            status, _, body = self.web.exchange("draft/2", dict(guard, draft_focus=focus, answer=text))
            self.assertEqual(status, 200, body)
            if focus == "0":
                focus_zero = json.loads(body)["revision"]
        self.assertEqual(self.web.exchange("draft/2", dict(guard, draft_focus="99", answer="no such focus"))[0], 409)
        self.assertEqual(self.web.exchange("save", {"consent": "yes", "persist_drafts": "yes"})[0], 303)
        self.web = Transport(study.Desk(self.run, lambda: self.now))
        resumed = self.page(self.finding)
        self.assertIn('required>Draft about the upper bound</textarea>', resumed)
        self.assertIn('required>Draft about the lower bound</textarea>', resumed)
        self.assertNotIn("Draft about", self.web.exchange("export", {"download": "yes"})[2])
        fields = dict(guard, focus="0", draft_revision=focus_zero, answer="A route gives an upper bound.")
        self.assertEqual(self.web.exchange("revise/2", fields)[0], 303)
        self.assertIn("Check your revised reasoning", self.page(self.finding))
        self.assertNotIn("Draft about", (self.private / "study/session.json").read_text())
        self.assertEqual(self.web.exchange("draft/2", dict(guard, draft_focus="1", answer="stale"))[0], 409)

    def test_revised_evidence_rejects_old_repeat_and_preserves_cancellation(self):
        self.complete_transfer()
        self.submit(self.finding, "schedule/2", days="3")
        self.now += 3 * DAY
        old = Form(self.page(self.finding)).values
        self.assertEqual(self.web.exchange("draft/2", dict(old, answer="old evidence response"))[0], 200)
        network = self.plugin / "network.json"
        edges = json.loads(network.read_text())
        edges[3][2] += 1
        network.write_text(json.dumps(edges))
        self.assertEqual(self.web.exchange(self.finding)[0], 409)
        self.assertIn("Cancel this schedule", self.page("privacy"))
        subprocess.run(
            [sys.executable, ROOT / "xfactor.py", "recheck", self.run], check=True, capture_output=True
        )
        self.assertIn("Teach it back", self.page(self.finding))
        self.assertNotIn("old evidence response", self.page(self.finding))
        self.assertEqual(self.web.exchange("answer/2", dict(old, answer="late"))[0], 409)
        self.assertEqual(self.web.exchange("draft/2", dict(old, answer="late"))[0], 409)
        self.submit("privacy", "cancel/2")
        self.assertNotIn("Cancel this schedule", self.page("privacy"))


if __name__ == "__main__":
    unittest.main()
