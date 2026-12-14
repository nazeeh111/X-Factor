"""The command owner must receive the actual exit code after observation."""
import select
import subprocess
import sys
import time
import unittest

from integrations.adapter_io import _kqueue_exited, has_exited


class ChildStatus(unittest.TestCase):
    def observe(self, check):
        code = "import sys; print('ready', flush=True); sys.stdin.read(); sys.exit(7)"
        with subprocess.Popen([sys.executable, "-S", "-c", code], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as child:
            self.assertEqual(child.stdout.readline(), b"ready\n")
            self.assertFalse(check(child))
            child.stdin.close()
            deadline = time.monotonic() + 5
            while not check(child) and time.monotonic() < deadline:
                time.sleep(.005)
            self.assertTrue(check(child))
            self.assertTrue(check(child))
            self.assertIsNone(child.returncode)
            self.assertEqual(child.wait(timeout=5), 7)

    def test_exit_observation_preserves_nonzero_status(self):
        self.observe(has_exited)

    @unittest.skipUnless(hasattr(select, "kqueue"), "kqueue is available on BSD and macOS")
    def test_native_kqueue_also_when_waitid_exists(self):
        self.observe(lambda child: _kqueue_exited(child.pid))
