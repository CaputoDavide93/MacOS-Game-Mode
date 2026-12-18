"""scripts/lint-shell.sh must fail on a shellcheck warning and must say so when it
skips shellcheck; it may never swallow a real warning."""
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "lint-shell.sh"


def run(path_dirs, **env):
    base = {"PATH": os.pathsep.join(path_dirs + ["/usr/bin", "/bin"]), "HOME": "/nonexistent"}
    base.update(env)
    return subprocess.run(["/bin/bash", str(SCRIPT)], capture_output=True, text=True, env=base)


def fake_shellcheck(directory, status, text):
    path = Path(directory) / "shellcheck"
    path.write_text(f"#!/bin/sh\necho '{text}' >&2\nexit {status}\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class LintShell(unittest.TestCase):
    def test_a_shellcheck_warning_fails_the_lint(self):
        with tempfile.TemporaryDirectory() as d:
            fake_shellcheck(d, 1, "SC2086: warning")
            r = run([d])
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("SC2086", r.stderr)

    def test_a_clean_shellcheck_passes(self):
        with tempfile.TemporaryDirectory() as d:
            fake_shellcheck(d, 0, "")
            r = run([d])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("shellcheck ok", r.stdout)

    def test_a_missing_shellcheck_is_skipped_with_a_visible_message(self):
        if any((Path(p) / "shellcheck").exists() for p in ("/usr/bin", "/bin")):
            self.skipTest("shellcheck lives in a system folder here")
        r = run([])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SKIPPED shellcheck", r.stderr)

    def test_a_missing_shellcheck_fails_in_ci(self):
        if any((Path(p) / "shellcheck").exists() for p in ("/usr/bin", "/bin")):
            self.skipTest("shellcheck lives in a system folder here")
        r = run([], CI="true")
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
