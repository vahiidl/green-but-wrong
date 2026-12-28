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
            (root / "cases/unlisted.py").touch()
            result = subprocess.run([sys.executable, "-B", "check-installed.py"], cwd=root,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("cases.csv disagree", result.stderr)

    def check_pair(self, old, new, status, first, second, *, record=True, julia=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(ROOT / "check-case", root)
            # Stand in for uv. Print the supplied pytest output and exit code.
            tool = "docker" if julia else "uv"
            uv = root / tool
            uv.write_text('#!/bin/sh\nif [ "$4" = yes ]; then echo \'<testcase name="one"/>\' > .check-case.xml; fi\n'
                          'printf "%b" "$2"\nexit "$3"\n')
            uv.chmod(0o755)
            name = "case.jl" if julia else "case.py"
            (root / name).write_text(
                "# Fix: https://example.org/fix\n# package affected: 1 | repaired: 2\n"
                "# Wrong values: 9\n"
                f"# {tool} run {shlex.quote(old)} 1 yes\n"
                f"# {tool} run {shlex.quote(new)} {int(' failed' in new)} {'yes' if record else 'no'}\n")
            summary = root / "summary"
            result = subprocess.run(["./check-case", name], cwd=root,
                                    env=dict(os.environ, PATH=tmp + ":" + os.environ["PATH"],
                                             CASE_SUMMARY=str(summary)), capture_output=True, text=True)
            self.assertEqual(result.returncode, status, result.stdout)
            self.assertEqual([x.strip() for x in summary.read_text().split("|")[2:4]], [first, second])
            return result.stdout

    def test_extra_header_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case.py"
            header = (ROOT / "cases/numpy-zero-weight.py").read_text().split("# uv run")[0]
            path.write_text(header + "# uv run unused\n" * 3)
            result = subprocess.run([ROOT / "check-case", path], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("found 3 commands", result.stdout)

    def test_printing_passed_does_not_run_a_test(self):
        output = self.check_pair(ASSERTION, PASS, 1, "Assertion failed", "Setup or execution problem",
                                 record=False)
        self.assertIn("No pytest test recorded", output)
        self.check_pair(ASSERTION, "", 1, "Assertion failed", "Setup or execution problem", record=False)

    def test_julia_distinguishes_a_test_failure_from_a_failed_build(self):
        summary = "Test Summary: | Pass  Total"
        self.check_pair("Test Failed", summary, 0, "Assertion failed", "Pass", julia=True)
        self.check_pair("Build failed", summary, 1, "Setup or execution problem", "Pass", julia=True)
        self.check_pair("Test Failed", "", 1, "Assertion failed", "Setup or execution problem", julia=True)

    def test_plural_header(self):
        self.check_pair(ASSERTION, PASS, 0, "Assertion failed", "Pass")

    def test_skip_is_incomplete(self):
        for kind in ("skipped", "xfailed", "xpassed"):
            self.check_pair(ASSERTION, f"1 passed, 1 {kind} in 0.1s", 1,
                            "Assertion failed", "Setup or execution problem")

    def test_exception_is_not_a_catch(self):
        output = self.check_pair(ERROR, PASS, 1, "Setup or execution problem", "Pass")
        self.assertIn("TypeError: invalid input", output)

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
                path.write_text("def test_one():\n    pass\n")
                status, detail = check(dict(project="scikit-learn", function_name="example", test=str(path)))
                self.assertEqual(status, "blocked")
                self.assertIn("not all assertions ran", detail)
