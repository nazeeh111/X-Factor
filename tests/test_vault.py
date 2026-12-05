import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrations import vault
import test_handoff as fixtures


class ProjectVault(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "working project"
        self.project.mkdir()
        self.folder = self.project.parent / "Lab Notes"
        self.launcher = fixtures.ENGINE.parent / "research"

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, self.launcher, *map(str, args)], cwd=self.project,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.strip() if success else result.stderr

    def setup(self, *args, success=True):
        result = self.cli("--setup", *args, success=success)
        return json.loads(result) if success else result

    def test_skip_connect_create_and_relocate(self):
        self.assertFalse(self.setup()["vault_offer_answered"])
        self.assertTrue(self.setup("--no-vault")["vault_offer_answered"])
        self.assertIsNone(self.setup()["vault"])
        self.assertFalse(self.folder.exists())
        self.setup("--vault", self.folder, success=False)
        self.assertFalse(self.folder.exists())
        connected = self.setup("--create-vault", self.folder)
        self.assertEqual(connected["vault"], str(self.folder))
        self.assertEqual(self.setup("--create-vault", self.folder), connected)
        self.assertEqual(list(self.folder.iterdir()), [])
        personal = self.folder / "Journal.md"
        personal.write_text("Private existing notes.")
        renamed = self.folder.with_name("Relocated")
        self.folder.rename(renamed)
        self.folder.mkdir()
        self.setup("--create-vault", self.folder, success=False)
        with self.assertRaisesRegex(ValueError, "folder changed"):
            vault.save(self.project, "test", "result")
        self.assertFalse(list(self.folder.iterdir()))
        self.assertEqual(self.setup("--vault", renamed)["vault"], str(renamed))
        self.assertEqual(self.setup("--no-vault")["vault"], None)
        self.assertEqual((renamed / personal.name).read_text(), "Private existing notes.")
        self.assertEqual(json.loads((self.project / ".x-factor/preferences.json").read_bytes()),
                         {"version": 1, "learning": "off", "involvement": "autonomous"})

    def test_deferred_cancel_and_failed_publication(self):
        self.setup()
        marker = self.project / vault.RECORD
        for answers in (["3", ""], [EOFError]):
            with patch("builtins.input", side_effect=answers), patch("sys.stderr"):
                self.assertFalse(vault.configure(self.project, None, None, True)["vault_offer_answered"])
            self.assertFalse(marker.exists())
        with patch("pathlib.Path.replace", side_effect=PermissionError("Cannot save choice")):
            with self.assertRaises(PermissionError):
                vault.configure(self.project, "create", self.folder, False)
        self.assertFalse(marker.exists())
        self.assertFalse(self.folder.exists())
        self.setup("--create-vault", self.folder)

    def test_existing_vault_exports_checked_state_without_clobbering(self):
        self.folder.mkdir()
        self.setup("--create-vault", self.folder, success=False)
        self.setup("--vault", self.folder)
        f = fixtures.Handoff()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.start()
        f.submit(3)
        note = Path(self.cli("--save-note", f.run))
        self.assertEqual(note.parent, self.folder)
        self.assertEqual(note.read_bytes(), f.note().encode())
        self.assertIn("The minimum is 3.", note.read_text())
        self.assertEqual(self.cli("--save-note", f.run), str(note))
        self.assertEqual(list(self.folder.iterdir()), [note])
        note.write_text("A researcher's edits.")
        self.cli("--save-note", f.run, success=False)
        self.assertEqual(note.read_text(), "A researcher's edits.")
        f.data.write_text("[1,3,5]")
        stale = Path(self.cli("--save-note", f.run))
        self.assertNotEqual(note, stale)
        self.assertIn("needs a fresh check", stale.read_text())
        self.assertNotIn("The minimum is 3.", stale.read_text())
        renamed = self.folder.with_name("Elsewhere")
        self.folder.rename(renamed)
        self.assertIn("Reconnect", self.cli("--save-note", f.run, success=False))
        self.assertFalse(self.folder.exists())
