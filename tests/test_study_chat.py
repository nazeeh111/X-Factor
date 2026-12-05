"""Replay a native host's selected finding and the learner's manual chat handoff."""

from contextlib import redirect_stderr, redirect_stdout
from html import unescape
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import MagicMock, patch

import test_study as desk
from integrations import study, study_lessons


class NativeChat(unittest.TestCase):
    setUp = desk.Study.setUp
    page = desk.Study.page
    submit = desk.Study.submit

    def launch(self, *args):
        listener = MagicMock(server_port=4321, prefix="/private/")
        listener.__enter__.return_value = listener
        with patch.object(study, "serve", return_value=listener), redirect_stdout(StringIO()) as out:
            study.main([str(self.run), *args])
        return out.getvalue().strip().removeprefix("Open http://127.0.0.1:4321/private/")

    def test_selected_attempt_and_supplementary_claim_open_at_exact_version(self):
        response = json.loads(self.state.read_bytes())["history"][1]["response"]
        certificate = self.run.parent / "certificate.json"
        certificate.write_text(json.dumps({key: response[key] for key in ("request_id", "certificate")}))
        receipt = subprocess.run(
            [sys.executable, desk.ROOT / "xfactor.py", "check-claim", self.run, "--attempt", "2",
             "--config", self.plugin / "config.json", "--certificate", certificate],
            check=True, capture_output=True, text=True,
        )
        claim = Path(json.loads(receipt.stdout)["source"]).stem
        self.assertEqual(self.launch(), "")
        for key, option in (("2", "--attempt"), (claim, "--claim")):
            card = study_lessons.catalog(self.run)[1][key]
            path = self.launch(option, key)
            self.assertEqual(path, "study/" + key + "?version=" + card["version"])
            self.assertIn(card["label"], self.page(path))
            self.assertEqual(self.web.exchange(path + "0")[0], 409)
        for args in (("--attempt", "1"), ("--claim", "2")):
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                self.launch(*args)
        (self.plugin / "network.json").write_text("[]")
        self.assertEqual(self.web.exchange(path)[0], 409)

    def test_preview_is_local_scoped_and_uncued_recall_stays_uncued(self):
        state_before = self.state.read_bytes()
        version = study_lessons.catalog(self.run)[1]["2"]["version"]
        path = "question/2?version=" + version
        self.assertIn(path, self.page("study/2"))
        question = "What changes if every label decreases by two?"
        form = dict(desk.Form(self.page(path)).values, question=question, pointer="/labels/T")
        with patch.object(study.host_tutor, "reply") as send:
            code, _, preview = self.web.exchange("tutor/2", form)
            self.assertEqual(code, 200, preview)
            packet = json.loads(unescape(re.search(r'<textarea id="chat-message"[^>]*>(.*?)</textarea>', preview, re.S)[1]))
            self.assertEqual((packet["question"], packet["checkpoint"], packet["evidence_version"]),
                             (question, "state.json#/history/1", version))
            self.assertEqual((packet["certificate_pointer"], packet["certificate_value"]), ("/labels/T", 7))
            self.assertEqual(packet["checked_claim"], self.claim)
            self.assertNotIn("127.0.0.1", json.dumps(packet))
            self.assertNotIn("session", packet)
            self.assertEqual(self.web.exchange("tutor/2", dict(form, send="anything"))[0], 409)
            self.assertEqual(self.web.exchange("tutor/2", dict(form, version="old"))[0], 409)
            send.assert_not_called()
        self.submit("study/2", "answer/2", answer="My private response.")
        form.update(desk.Form(self.page(path)).values)
        self.assertNotIn("My private response.", self.web.exchange("tutor/2", form)[2])
        self.submit("study/2", "reflect/2", rating="ready")
        self.now += study_lessons.DAY
        self.assertNotIn("Ask in your research chat", self.page("study/2"))
        self.assertEqual(self.web.exchange(path)[0], 404)
        self.assertEqual(self.web.exchange("tutor/2", form)[0], 409)
        self.assertEqual(self.state.read_bytes(), state_before)
        self.assertFalse(self.private.exists())
