from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import run


class Runner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads((run.ROOT / "raw/manifest.json").read_text())
        cls.commit = cls.saved["text_commit"]
        cls.full = run.prompts(None, True)

    def test_archived_prompts_without_git(self):
        with patch("run.subprocess.check_output", side_effect=AssertionError("Git called")):
            include = self.saved["existing_tests"]
            prompts = run.prompts(None, include)
            self.assertEqual(self.saved, run.manifest(prompts, self.commit, include))

    def test_schedule(self):
        prompts = self.full
        jobs = run.jobs(prompts)
        self.assertEqual(len(jobs), 480)
        self.assertEqual(len(set(jobs)), 480)
        self.assertEqual(sum(j[1] == "facts-only" for j in jobs), 48)
        self.assertEqual(jobs, run.jobs(dict(reversed(list(prompts.items())))))
        for label in run.warnings():
            test = prompts[label, "test"].removesuffix(run.QUESTION)
            self.assertTrue(prompts[label, "facts"].startswith(test))
            self.assertTrue(prompts[label, "free"].startswith(test))
            check = prompts[label, "facts-only"]
            self.assertNotIn("```python", check)
            self.assertTrue(prompts[label, "facts"].endswith(check))

    def test_confidence_can_be_even_odds(self):
        answer = dict(verdict=run.REAL, reason="Tie", recognised="no", confidence=50)
        self.assertEqual(run.parse(json.dumps(answer)), answer)

    def test_selection_reproduces_four_per_project_limit(self):
        result = subprocess.run([sys.executable, "select_warnings.py"], cwd=run.ROOT,
                                capture_output=True, check=True, text=True)
        self.assertEqual(result.stdout, (run.ROOT / "selected.csv").read_text())

    def test_first_input_and_all_three(self):
        folder = run.ROOT / "first-line"
        # Two scalars, same shape. A change at the second index is the first flag.
        check = """from score import compare
a = ([2], [(1, 0), (2, 0)])
b = ([2], [(1, 0), (4, 0)])
assert compare(a, b)[:2] == ('flag', 1)
"""
        subprocess.run([sys.executable, "-c", check], cwd=folder, check=True)
        result = subprocess.check_output([sys.executable, "counts.py"], cwd=folder, text=True)
        # Count distinct cases with a reviewed hit at rank one, or at any rank.
        self.assertIn("216 pieces", result)  # 12 cases × 2 models × 3 requests × 3 pieces
        self.assertIn("astra 1 12 7 4 ", result)

    def test_omit_existing_tests(self):
        short = run.prompts(None, False)
        self.assertEqual(run.jobs(short), run.jobs(self.full))
        for key, prompt in self.full.items():
            if key[1] == "test":
                self.assertEqual(prompt, short[key])
            else:
                body = prompt.removesuffix("\n\n" + run.QUESTION)
                expected, last = body.rsplit("\n\n", 1)
                self.assertNotIn(last, short[key])
                self.assertEqual(short[key], expected + "\n\n" + run.QUESTION)
        with patch("run.subprocess.check_output", return_value="only one paragraph"):
            with self.assertRaises(ValueError):
                run.explanation(self.commit, "w01", "free", False)

    def test_manifest(self):
        data = run.manifest(self.full, self.commit, True)
        self.assertEqual(len(data["text_commit"]), 40)
        self.assertEqual(len(data["prompt_sha256"]), 96)
        for (label, version), prompt in self.full.items():
            self.assertEqual(data["prompt_sha256"][f"{label}/{version}"],
                             sha256(prompt.encode("utf-8")).hexdigest())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            run.check_manifest(path, data)
            run.check_manifest(path, data)
            for change in (dict(existing_tests=False), dict(text_commit="0" * 40),
                           dict(prompt_sha256={})):
                with self.assertRaises(ValueError):
                    run.check_manifest(path, data | change)
            (path / "manifest.json").unlink()
            (path / "answer.txt").touch()
            with self.assertRaises(ValueError):
                run.check_manifest(path, data)

    def test_pilot(self):
        for label in run.PILOT:
            for model in run.MODELS:
                answer = run.read_answer(run.ROOT / "pilot", (label, "test", model, 1))
                self.assertIsNotNone(answer)

    def test_private_output_is_never_saved_or_printed(self):
        job = ("example", "facts", run.MODELS[0], 1)
        with tempfile.TemporaryDirectory() as folder, patch("run.ask") as ask, \
                patch("sys.stdout", new_callable=StringIO) as output:
            path = Path(folder)
            for value in (str(Path.home()), Path.home().name, "a@example.invalid",
                          "bearer example", "sk-" + "x" * 24, "x" * 64,
                          r"\u002fhome\u002fexample", "%2Fhome%2Fexample"):
                ask.return_value = json.dumps(dict(verdict=run.REAL, recognised="no",
                                                   confidence=80, reason=value))
                with self.assertRaises(run.PrivateData):
                    run.read_answer(path, job, "prompt")
            self.assertEqual(list(path.iterdir()), [])
            self.assertEqual(output.getvalue(), "")
        with self.assertRaises(run.PrivateData):
            run.checked("Malformed output containing a short example", ["short example"])

    def test_retry_and_resume(self):
        good = json.dumps(dict(verdict=run.REAL, recognised="no", confidence=75, reason="Why."))
        job = ("example", "free", run.MODELS[0], 1)
        with tempfile.TemporaryDirectory() as folder, patch("run.ask") as ask:
            path = Path(folder)
            ask.side_effect = ["bad", RuntimeError("interrupted"), good]
            with self.assertRaises(RuntimeError):
                run.read_answer(path, job, "prompt")
            self.assertEqual(run.read_answer(path, job, "prompt"), json.loads(good))
            self.assertEqual(run.read_answer(path, job), json.loads(good))
            self.assertEqual(ask.call_count, 3)
            self.assertEqual(len(list(path.rglob("*.txt"))), 2)

    def test_unreadable(self):
        job = ("example", "facts", run.MODELS[1], 1)
        with tempfile.TemporaryDirectory() as folder, patch("run.ask") as ask:
            ask.side_effect = ["missing JSON", "{}"]
            self.assertIsNone(run.read_answer(Path(folder), job, "prompt"))
            self.assertIsNone(run.read_answer(Path(folder), job, "prompt"))
            self.assertEqual(ask.call_count, 2)

    def test_stop_after_eleven_unreadable_retries(self):
        order = run.jobs(self.full)
        with patch("run.read_answer", return_value=None) as read:
            run.collect(None, order[:10], self.full)
            read.reset_mock()
            with self.assertRaises(SystemExit):
                run.collect(None, order, self.full)
            self.assertGreaterEqual(read.call_count, 11)
            self.assertLessEqual(read.call_count, 14)


if __name__ == "__main__":
    unittest.main()
