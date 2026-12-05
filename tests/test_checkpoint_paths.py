"""Exercise checkpoint arguments through the installed launcher's command surface."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrations import study

ENGINE = Path(__file__).resolve().parents[1]
RESEARCH = ENGINE / "research"


class CheckpointPaths(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name).resolve()

    def command(self, *args):
        return subprocess.run(list(map(str, args)), cwd=self.project, capture_output=True, text=True,
                              timeout=10)

    def test_existing_file_and_directory_choose_the_same_pending_request(self):
        run = self.project / "state.json"  # A run directory itself may carry this name.
        start = self.command(RESEARCH, "--native", "--run", run, "Count the measurements.")
        self.assertEqual(start.returncode, 0, start.stderr)
        request = json.loads(start.stdout)["request_id"]
        checkpoint = run / "state.json"
        for path in (run, checkpoint):
            resume = self.command(RESEARCH, "--resume", path)
            self.assertEqual(resume.returncode, 0, resume.stderr)
            self.assertEqual(json.loads(resume.stdout)["request_id"], request)
        progress = self.command(RESEARCH, "--progress", checkpoint)
        self.assertEqual(progress.returncode, 0, progress.stderr)
        self.assertEqual(json.loads(progress.stdout)["run"], str(run))
        self.assertEqual(json.loads(progress.stdout)["completed_rounds"], 0)
        cancelled = self.command(RESEARCH, "--cancel", checkpoint)
        self.assertEqual(cancelled.returncode, 0, cancelled.stderr)
        self.assertEqual(json.loads(cancelled.stdout)["status"], "cancelled")

    def test_wrong_run_reports_recovery_before_writing(self):
        collection = self.project / "research-runs"
        collection.mkdir()
        for argv in (
            (RESEARCH, "--resume", collection),
            (RESEARCH, "--progress", collection / "typo"),
            (RESEARCH, "--cancel", collection),
            (RESEARCH, "--save-note", collection),
            (RESEARCH, "--amend", collection, "A changed objective"),
            (RESEARCH, "--study", collection),
            (RESEARCH, "--export", collection, "--attempt", "1", "--out", self.project / "claim.zip"),
            (sys.executable, ENGINE / "xfactor.py", "status", collection),
        ):
            with self.subTest(argv=argv):
                result = self.command(*argv)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("--progress", result.stderr)
                self.assertIn("state.json", result.stderr)
                self.assertEqual(list(collection.iterdir()), [])

    def test_stopping_study_accepts_a_deleted_run(self):
        run = self.project / "removed"
        with patch("integrations.study_launcher.announce", return_value=True) as announce:
            study.main([str(run), "--stop"])
        announce.assert_called_once_with(run, "stop")
