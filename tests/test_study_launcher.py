import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

from integrations import study_launcher

ENGINE = Path(__file__).resolve().parents[1]


class StudyWindow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name).resolve()
        self.run_dir = self.project / "run"
        self.log = self.project / "browser-log"
        browser = self.project / "record-browser"
        browser.write_text('#!/bin/sh\nprintf "%s\\n" "$1" >> "$STUDY_LOG"\n')
        browser.chmod(0o700)
        self.env = {**os.environ, "BROWSER": str(browser) + " %s", "STUDY_LOG": str(self.log)}

    def cli(self, *args):
        return subprocess.run([str(ENGINE / "research"), *map(str, args)], cwd=self.project,
                              env=self.env, text=True, capture_output=True, check=True, timeout=15)

    def test_managed_verified_window_is_reused_and_stops(self):
        try:
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
        except PermissionError:
            self.skipTest("Local socket binding is restricted")
        self.addCleanup(self.cli, "--study", self.run_dir, "--stop")
        self.cli("--setup", "--project", self.project, "--learning", "both", "--involvement",
                 "autonomous", "--study-open", "auto", "--no-vault", "--stack-tool", "none")
        example = ENGINE / "examples/plug-in"
        result = self.cli("--config", example / "config.json", "--goal-file", example / "objective.txt",
                          "--run", self.run_dir)
        self.assertEqual(json.loads(result.stdout)["status"], "verified")
        opened = [line.removeprefix("Study: ") for line in result.stderr.splitlines() if line.startswith("Study: ")]
        self.assertEqual(len(opened), 1, result.stderr)
        url, = opened
        self.assertIn("/study/2?version=", url)
        from urllib.request import build_opener, ProxyHandler
        with build_opener(ProxyHandler({})).open(url, timeout=2) as response:
            self.assertIn("route", response.read().decode().lower())
        again = self.cli("--resume", self.run_dir)
        self.assertNotIn("Study: ", again.stderr)
        explicit = self.cli("--study", self.run_dir, "--open", "--attempt", "2")
        self.assertIn("Study: " + url + "\n", explicit.stderr)
        for _ in range(50):
            if self.log.exists() and len(self.log.read_text().splitlines()) >= 2:
                break
            time.sleep(0.02)
        self.assertEqual(self.log.read_text().splitlines(), [url, url])
        self.assertIn("closed", self.cli("--study", self.run_dir, "--stop").stderr)
        resumed = self.cli("--resume", self.run_dir)
        self.assertNotIn("Study: ", resumed.stderr)
        with self.assertRaises((FileNotFoundError, ConnectionRefusedError)):
            study_launcher.command(study_launcher.control_path(self.run_dir), "open")

    def test_end_schedule_and_failed_open_offer_once(self):
        from xfactor import maybe_open_study
        self.cli("--setup", "--project", self.project, "--learning", "end", "--involvement", "autonomous",
                 "--study-open", "manual", "--no-vault", "--stack-tool", "none")
        example = ENGINE / "examples/plug-in"
        self.cli("--config", example / "config.json", "--goal-file", example / "objective.txt",
                 "--run", self.run_dir)
        data = json.loads((self.run_dir / "state.json").read_bytes())
        self.cli("--setup", "--project", self.project, "--study-open", "auto")
        with patch.object(study_launcher, "announce", return_value=False) as opened:
            maybe_open_study(self.run_dir, {**data, "status": "active"})
            opened.assert_not_called()
            maybe_open_study(self.run_dir, data)
            maybe_open_study(self.run_dir, data)
            opened.assert_called_once()
            self.assertIn("study/2?version=", opened.call_args.args[2])

    def test_eligibility_precedes_session_creation(self):
        self.cli("--setup", "--project", self.project, "--learning", "throughout", "--involvement",
                 "autonomous", "--study-open", "auto", "--no-vault", "--stack-tool", "none")
        response = self.cli("--run", self.run_dir, "--native", "Count the possible states.")
        self.assertNotIn("Study: ", response.stderr)
        data = json.loads((self.run_dir / "state.json").read_text())
        for status in ("partial", "conditional", "unresolved"):
            cards = {"1": {"finding": {"status": status}}}
            with patch("integrations.study_lessons.catalog", return_value=("", cards, [])), \
                    patch.object(study_launcher, "announce") as open_study:
                study_launcher.schedule(self.run_dir, data)
                open_study.assert_not_called()
        self.assertFalse((self.run_dir / ".learner-practice").exists())


if __name__ == "__main__":
    unittest.main()
