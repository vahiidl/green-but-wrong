"""Feed known pytest outcomes to the two command-line checks, offline."""
import os
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
ASSERTION = r"E   assert 9 == 3\n1 failed in 0.1s"
PASS = "1 passed in 0.1s"
ERROR = r"E   TypeError: invalid input\n1 failed in 0.1s"


class Commands(unittest.TestCase):
    def test_incomplete_installation_explains_exit_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(ROOT / "check-installed.py", root)
            (root / "cases").mkdir()
            (root / "cases.csv").write_text(
                "language,project,function_name,test\nPython,samplelib,example,cases/example.py\n")
            (root / "cases/example.py").write_text("import pytest\n")
            # With -S there are no site packages. Try an absent library,
            # then a present library whose example needs pytest.
            for present in (False, True):
                if present:
                    (root / "samplelib.py").touch()
                result = subprocess.run([sys.executable, "-B", "-S", "check-installed.py"],
                                        env=dict(os.environ, PYTHONPATH="", PYTHONSAFEPATH=""),
                                        cwd=root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result)
                self.assertIn("Exit 2", result.stdout)
                self.assertIn("cases/versions.md", result.stdout)
                self.assertIn("pytest" if present else "Not installed: samplelib", result.stdout)

    def check_pair(self, old, new, status, first, second):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(ROOT / "check-case", root)
            # Stand in for uv. Print the supplied pytest output and exit code.
            uv = root / "uv"
            uv.write_text('#!/bin/sh\nprintf "%b" "$2"\nexit "$3"\n')
            uv.chmod(0o755)
            (root / "case.py").write_text(
                "# Fix: https://example.org/fix\n# package affected: 1 | repaired: 2\n"
                "# Wrong values: 9\n"
                f"# uv run {shlex.quote(old)} 1\n"
                f"# uv run {shlex.quote(new)} {int('failed' in new)}\n")
            summary = root / "summary"
            result = subprocess.run(["./check-case", "case.py"], cwd=root,
                                    env=dict(os.environ, PATH=tmp + ":" + os.environ["PATH"],
                                             CASE_SUMMARY=str(summary)), capture_output=True, text=True)
            self.assertEqual(result.returncode, status, result.stdout)
            self.assertEqual([x.strip() for x in summary.read_text().split("|")[2:4]], [first, second])

    def test_plural_header(self):
        self.check_pair(ASSERTION, PASS, 0, "Assertion failed", "Pass")

    def test_skip_is_incomplete(self):
        self.check_pair(ASSERTION, "1 passed, 1 skipped in 0.1s", 1,
                        "Assertion failed", "Setup or execution problem")

    def test_exception_is_not_a_catch(self):
        self.check_pair(ERROR, PASS, 1, "Setup or execution problem", "Pass")

    def test_repair_uses_its_own_log(self):
        self.check_pair(ASSERTION, ERROR, 1, "Assertion failed", "Setup or execution problem")

    def test_distribution_name_differs_from_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case.py"
            path.write_text("def test_one():\n    assert 1 == 1\n")
            with patch("importlib.util.find_spec", lambda module: object() if module == "sklearn" else None):
                check = runpy.run_path(str(ROOT / "check-installed.py"))["check"]
                status, _ = check(dict(project="scikit-learn", function_name="example", test=str(path)))
            self.assertEqual(status, "passed")
