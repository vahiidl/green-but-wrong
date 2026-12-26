import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run


class Runner(unittest.TestCase):
    def test_schedule(self):
        prompts = run.prompts()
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

    def test_pilot(self):
        for label in run.PILOT:
            for model in run.MODELS:
                answer = run.read_answer(run.ROOT / "pilot", (label, "test", model, 1))
                self.assertIsNotNone(answer)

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


if __name__ == "__main__":
    unittest.main()
