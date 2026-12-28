from itertools import product
import unittest
from unittest.mock import patch

from run import FALSE, MODELS, REAL, VERSIONS, jobs
from score import compare, report, version_score


def reply(verdict, confidence=80, recognised="no"):
    return dict(verdict=verdict, confidence=confidence, recognised=recognised, reason="Example.")


class Scoring(unittest.TestCase):
    def test_project_weights_and_ties(self):
        projects = dict(a="one", b="one", c="two")
        result = compare(projects, dict(a=3, b=3, c=-3), 3)
        self.assertAlmostEqual(result["points"], 100 / 3)
        self.assertEqual(result["interval95"], [-100, 100])
        self.assertEqual(result["p"], 1)
        self.assertFalse(result["passes"])
        # Three warnings but only two independent signs.
        self.assertEqual(compare(projects, dict(a=3, b=3, c=3), 3)["p"], 0.5)

    def test_threshold(self):
        projects = {i: i % 6 for i in range(10)}
        result = compare(projects, {i: int(i < 6) for i in projects}, 6)
        self.assertEqual(result["points"], 10)
        self.assertGreater(result["interval95"][0], 0)
        self.assertEqual(result["p"], 2 / 64)
        self.assertTrue(result["passes"])
        # An interval starting at exactly zero includes no change.
        with patch("score.quantiles", return_value=[0, 20]):
            self.assertFalse(compare(projects, {i: int(i < 6) for i in projects}, 6)["passes"])
        projects[10] = 0
        self.assertFalse(compare(projects, {i: int(i < 6) for i in projects}, 6)["passes"])

    def test_unreadable_counts_as_wrong_without_inventing_a_verdict(self):
        rows = [("a", None), ("a", reply(FALSE, 70)), ("b", reply(REAL)), ("b", reply(FALSE, 90))]
        hits, v = version_score(dict(a=REAL, b=FALSE), rows)
        self.assertEqual(hits, dict(a=0, b=1))
        self.assertEqual(v["accuracy"], 0.25)
        self.assertEqual(v["real_errors_dismissed"], 1)
        self.assertEqual(v["false_alarms_accepted"], 1)
        self.assertEqual(v["unreadable_wrong"], 1)
        self.assertEqual(v["confidence"], 80)
        self.assertEqual(v["confidence_right"], 90)
        self.assertEqual(v["confidence_wrong"], 75)
        _, v = version_score(dict(a=REAL), [("a", reply(FALSE))])
        self.assertEqual((v["real_errors_dismissed"], v["false_alarms_accepted"]), (1, 0))

    def test_full_report(self):
        projects = {i: i % 6 for i in range(7)}
        sides = {i: REAL if i < 3 else FALSE for i in projects}
        answers = {}
        for job in jobs(product(sides, VERSIONS)):
            w, version, model, repeat = job
            right = version == "facts" or (version == "test" and model == MODELS[0])
            opposite = FALSE if sides[w] == REAL else REAL
            answers[job] = reply(sides[w] if right else opposite)
        answers[1, "test", MODELS[0], 1]["recognised"] = "yes"
        answers[2, "facts-only", MODELS[0], 1]["recognised"] = "yes"
        data = report(projects, sides, answers)
        all_cases = data["all"]
        self.assertEqual(all_cases["project_only_max_accuracy"], 6 / 7)
        pooled = all_cases["pooled"]
        self.assertEqual(pooled["versions"]["facts-only"]["answers"], 14)
        self.assertEqual(pooled["versions"]["test"]["answers"], 42)
        self.assertEqual(pooled["facts_minus_test"]["interval95"], [50, 50])
        self.assertEqual(pooled["facts_minus_free"]["points"], 100)
        self.assertEqual(pooled["facts_help"], "shown")
        self.assertEqual(pooled["format_helps"], "shown")
        # Beating free alone is insufficient. Model 0 ties test.
        model = all_cases["by_model"][MODELS[0]]
        self.assertEqual(model["facts_help"], "not shown")
        self.assertEqual(model["format_helps"], "not shown")
        self.assertEqual(data["recognised_warnings"], [1])
        subset = data["without_recognised"]["pooled"]
        self.assertEqual(subset["versions"]["free"]["answers"], 36)
        self.assertEqual(subset["facts_minus_test"]["p"], 2 / 32)
        self.assertEqual(subset["facts_help"], "not shown")
        del answers[1, "test", MODELS[0], 1]
        with self.assertRaises(ValueError):
            report(projects, sides, answers)


if __name__ == "__main__":
    unittest.main()
