"""Run with python -m unittest here. No library installation beyond NumPy."""
import json
import runpy
import unittest

test = runpy.run_path("checks.py")
parse, unique = test["parse"], test["unique"]


class Format(unittest.TestCase):
    def test_duplicates(self):
        self.assertEqual(unique([("x", 2), ("x", 2)]), {"x": 2})
        for conflict in [False, 1]:
            with self.assertRaises(ValueError):
                unique([("x", 0), ("x", conflict)])

    def test_repeated_settings(self):
        for name, fixed in test["fixed"].items():
            _, data, expected = test["checks"][name]
            answer = dict(input={**data, **fixed}, expected=expected, reason="control")
            self.assertEqual(parse(name, json.dumps(answer)), (data, expected))
            for key in fixed:
                changed = dict(answer, input={**answer["input"], key: "different"})
                with self.assertRaises(ValueError):
                    parse(name, json.dumps(changed))

    def test_shape_and_keys(self):
        bad = ["null", "[]", "{}", '{"input":{},"expected":2,"reason":"x"}']
        for text in bad:
            with self.assertRaises((ValueError, TypeError)):
                parse("scipy", text)

    def test_numeric_strings(self):
        self.assertTrue(test["np"].isnan(test["array"](["nan"])[0]))
        self.assertEqual(test["array"](["1+2j"])[0], 1+2j)
        with self.assertRaises(ValueError):
            test["array"](["sum([1, 2])"])
