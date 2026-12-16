import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrations import setup, stack_tools


ROOT = Path(__file__).resolve().parents[1]


class StackOnboarding(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.project = self.root / "research project"
        self.project.mkdir()
        self.marker = self.project / setup.STACK_OFFER
        self.skills = self.project / "host skills"

    def command(self, *flags):
        return [str(ROOT / "research"), "--setup", "--project", str(self.project),
                "--skills-dir", "host skills", *flags]

    def test_closed_stdin_defers_offer_and_explicit_decline_stays_offline(self):
        # Exercise the public launcher with no Git available and record any attempt to call it.
        calls = self.root / "calls"
        git = self.root / "git"
        git.write_text('#!/bin/sh\necho called >> "$CALLS"\nexit 1\n')
        git.chmod(0o755)
        env = {**os.environ, "PATH": str(self.root), "CALLS": str(calls)}
        for flags, answered in (([], False), (["--stack-tool", "none"], True), ([], True)):
            result = subprocess.run([sys.executable, *self.command(*flags)], env=env,
                                    stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
            report = json.loads(result.stdout)
            self.assertIs(report["stack_offer_answered"], answered)
            self.assertEqual(report["stack_tools"], [])
            self.assertEqual(self.marker.exists(), answered)
        self.assertFalse(calls.exists())
        self.assertEqual([p.name for p in self.skills.iterdir()], ["project-z"])
        self.assertTrue((self.skills / "project-z" / "SKILL.md").is_file())

    def test_selection_names_and_numbers_reprompt_on_invalid_answer(self):
        with patch("builtins.input", side_effect=["missing", "1,3,1"]), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(setup.ask_stack_tools(), ["creative-reframing", "repo-presentation"])
        with patch("builtins.input", side_effect=EOFError), contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(setup.ask_stack_tools())

    def invoke_setup(self, *flags):
        output = io.StringIO()
        with patch.object(sys, "argv", ["setup.py", *self.command(*flags)[2:]]), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(io.StringIO()):
            setup.main()
        return json.loads(output.getvalue())

    def test_damaged_download_preserves_core_then_retries_selected_skills_offline(self):
        # Construct a real Git source. Each directory has its own independent revision tree.
        source = self.root / "fixture"
        source.mkdir()

        def git(*args):
            return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null", "-C", str(source),
                                            *args], text=True, stderr=subprocess.PIPE).strip()

        with patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                                     "GIT_ALLOW_PROTOCOL": "file"}):
            git("init", "--quiet", "--template=")
            for name in stack_tools.CHOICES:
                directory = source / "addons" / name
                (directory / "references").mkdir(parents=True)
                (directory / "SKILL.md").write_text(f"# {name}\nRead references/example.md\n")
                (directory / "references" / "example.md").write_text(f"Example for {name}\n")
            git("add", "addons")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgSign=false", "commit", "--quiet", "-m", "Test methods")
            revision = git("rev-parse", "HEAD")
            trees = {name: git("rev-parse", f"HEAD:addons/{name}") for name in stack_tools.CHOICES}

            selected = ["repo-presentation", "creative-reframing"]
            flags = ["--stack-tool", selected[0], "--stack-tool", selected[1]]
            unrelated = self.skills / "existing" / "SKILL.md"
            unrelated.parent.mkdir(parents=True)
            unrelated.write_text("Local method\n")
            with patch.object(stack_tools, "REVISION", revision), patch.object(stack_tools, "SOURCE", source.as_uri()):
                with patch.object(stack_tools, "TREES", {**trees, selected[1]: "0" * 40}):
                    with self.assertRaises(SystemExit):
                        self.invoke_setup(*flags)
                self.assertFalse(self.marker.exists())
                self.assertTrue((self.skills / "project-z" / "SKILL.md").is_file())
                self.assertEqual(sorted(p.name for p in self.skills.iterdir()), ["existing", "project-z"])

                with patch.object(stack_tools, "TREES", trees):
                    result = self.invoke_setup(*flags)
                    self.assertEqual(result["stack_tools"], [f"host skills/{name}" for name in selected])
                    for name in selected:
                        self.assertEqual((self.skills / name / "references" / "example.md").read_text(),
                                         f"Example for {name}\n")
                    self.assertFalse((self.skills / "repository-docs").exists())
                    with patch.object(stack_tools, "git", side_effect=AssertionError("unexpected fetch")):
                        self.assertEqual(self.invoke_setup(*flags), result)
                        with self.assertRaises(SystemExit):
                            self.invoke_setup("--stack-tool", "none", "--stack-tool", selected[0])
                        local_edit = self.skills / selected[0] / "SKILL.md"
                        local_edit.write_text("Locally edited method\n")
                        with self.assertRaises(SystemExit):
                            self.invoke_setup(*flags)
                        self.assertEqual(local_edit.read_text(), "Locally edited method\n")
                self.assertEqual(unrelated.read_text(), "Local method\n")
