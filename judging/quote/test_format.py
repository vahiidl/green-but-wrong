"""Tests of the comparison and input boundary, without any model calls."""

from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

from checks import CASES, check, entries, run, variance


class Format(unittest.TestCase):
    def test_only_the_error_control_fails_on_the_old_version(self):
        # The old function doubles its argument. Only zero survives unchanged.
        case = (lambda x: 2*x, ((1,), 1), ((0,), 0))
        with patch.dict(CASES, example=case), patch("sys.argv", ["control", "example", "old"]):
            runpy.run_path("../run/control.py")
            with patch.object(Path, "read_text", return_value="[{}, {}, {}, {}]"):
                with self.assertRaisesRegex(SystemExit, "exactly three entries"):
                    runpy.run_path("../advice/release.py")

    def test_duplicates(self):
        same, conflict, _ = entries('[{"a":1,"a":1},{"a":1,"a":2},{}]')
        self.assertEqual(same, {"a": 1})
        self.assertIn("conflict", conflict)
        for text in ('[{}]', 'invalid', '[{}, {}, {}, {}]'):
            self.assertEqual(entries(text), [None] * 3)

    def test_categories_and_pairs(self):
        self.assertEqual(check(float("nan"), "nan")[0], "match")
        self.assertEqual(check(2, "nan")[0], "miss")
        self.assertEqual(check((1, 2), [1, 2.01])[0], "miss")
        self.assertEqual(check((9, 2), [1, 2])[0], "miss")
        self.assertEqual(check(1e-8, 0)[0], "match")
        self.assertEqual(check(2e-8, 0)[0], "miss")
        self.assertEqual(check(100000000.5, 100000000)[0], "match")
        self.assertEqual(check((1, 2), [1, 2.00000001])[0], "match")
        self.assertRaises(AssertionError, check, 1, [1])

    def test_data_only(self):
        row = dict(input={"values": [2, 4], "window": 2, "ddof": 1},
                   expected=2, reason="Squared distances total two.")
        for bad in (None, {}, dict(row, reason=""), dict(row, code="1+1"),
                    dict(row, input=dict(row["input"], window=True))):
            self.assertEqual(run(variance, bad)[0], "unusable")

    def test_missing_quote_does_not_change_score(self):
        row = dict(input={"x": 1}, expected=1, reason="Identity.")
        for version in (row, dict(row, quote="NONE"), dict(row, quote="copied")):
            self.assertEqual(run(lambda x: x, version)[0], "match")
