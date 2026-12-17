"""The on-disk schema and the commit point survive changes of encoding."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import xfactor


class CheckpointEncoding(TestCase):
    def test_compact_utf8_matches_the_library_on_both_sides_of_a_chunk(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            for n in (0, 1, 31, 32, 33, 63, 64, 65, 1200):
                with self.subTest(size=n):
                    entry = {"α": [1, 1.0, -0.0, True, None], '"\\\n': ["x},{", "😀"]}
                    state = {"objective": "ręsearch", "history": [entry] * n, "pending": None,
                             "rechecks": list(range(n + 1)), "status": "active"}
                    before = json.dumps(state, indent=2).encode()
                    path.write_bytes(before)
                    self.assertTrue(xfactor.same_json(xfactor.read_record(path), state))
                    self.assertEqual(path.read_bytes(), before)
                    xfactor.save(path, state)
                    expected = json.dumps(state, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                    self.assertEqual(path.read_bytes(), expected.encode())
                    self.assertTrue(xfactor.same_json(xfactor.read_record(path), state))
                    self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_error_late_in_a_list_preserves_the_pending_request(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            original = b'{"pending": {"request_id":"s-3"}}'
            path.write_bytes(original)
            for invalid, error in [(float("nan"), ValueError), (set(), TypeError), ("\ud800", UnicodeError)]:
                with self.assertRaises(error):
                    xfactor.save(path, dict(history=[{}] * 128 + [invalid]))
                self.assertEqual(path.read_bytes(), original)
                self.assertEqual(list(path.parent.iterdir()), [path])

    def test_failed_replacement_leaves_no_partial_alternative_checkpoint(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            path.write_bytes(b'{"old":1}')
            with patch.object(xfactor.os, "replace", side_effect=OSError("interrupted")):
                with self.assertRaisesRegex(OSError, "interrupted"):
                    xfactor.save(path, dict(new=2))
            self.assertEqual(path.read_bytes(), b'{"old":1}')
            self.assertEqual(list(path.parent.iterdir()), [path])
