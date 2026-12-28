"""Exercise the release adapters with pins/xarray-interp-new.txt."""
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

    def test_interpolation_method(self):
        # One quarter of the way from 2 to 10.
        interp = test["interp"]
        self.assertEqual(interp([0, 4], [2, 10], [1], "nearest", True), 2)
        self.assertEqual(interp([0, 4], [2, 10], [1], "linear", True), 4)
        with self.assertRaisesRegex(ValueError, "^coordinates$"):
            interp([0, 0], [2, 10], [0], "linear", False)

    def test_missing_weighted_observation(self):
        variance = test["variance"]
        self.assertTrue(test["np"].isnan(variance([1, "nan", 3], [1, 1, 1], False)))
        self.assertEqual(variance([1, "nan", 3], [1, 1, 1], True), 1)
        data = dict(values=[1, "nan", 3], weights=[1, 1, 1], skipna=False)
        self.assertEqual(test["compare"](variance, data, "nan")[0], "match")
        self.assertEqual(test["compare"](variance, data, 1)[0], "miss")
