"""Smoke tests against the actual command entry point."""
import subprocess
from pathlib import Path
import sys
import unittest

import uid_demo


def invoke(*args):
    script = Path(__file__).with_name("uid_demo.py")
    return subprocess.run([sys.executable, "-I", "-B", str(script), *args],
                          text=True, capture_output=True, timeout=30)


class SmokeTest(unittest.TestCase):
    def test_help(self):
        self.assertEqual(invoke("--help").returncode, 0)

    def test_runtime_boundary(self):
        if uid_demo.allowed_environment():
            self.skipTest("this process is inside the documented container")
        result = invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("disposable Linux container", result.stderr)

    def test_real_access_matrix(self):
        if not uid_demo.allowed_environment():
            self.skipTest("requires the documented disposable Linux container")
        result = invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "PASS: UID 10001 accessing UID 10001 fixture: read OK",
            "PASS: UID 10001 accessing UID 10002 fixture: denied (EACCES)",
            "PASS: UID 10002 accessing UID 10001 fixture: denied (EACCES)",
            "PASS: UID 10002 accessing UID 10002 fixture: read OK",
        ])


if __name__ == "__main__":
    unittest.main()
