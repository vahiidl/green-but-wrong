"""Recount the published runs and check the numbers a visitor sees."""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "judging/run"


def totals(rows):
    green = [r for r in rows if r["affected"] == "0"]
    warned = sum(r["warning"] == "yes" for r in green)
    return [len(rows), len(green), warned, len(green) - warned,
            sum(int(r["xfail"]) > 0 for r in green),
            sum(r["group"] == "red-recorded" for r in rows),
            sum(r["group"] == "red-other" for r in rows),
            sum(r["wrong"] == "true" for r in rows)]


class PublishedRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (RUN / "runs.csv").open() as f:
            cls.rows = list(csv.DictReader(f))

    def test_records(self):
        with (ROOT / "cases.csv").open() as f:
            projects = {r["name"]: r["project"] for r in csv.DictReader(f)}
        self.assertEqual(len(self.rows), 63)
        self.assertEqual(len({r["record"] for r in self.rows}), 63)
        self.assertEqual(len({(r["case"], r["model"], r["request"]) for r in self.rows}), 63)
        for r in self.rows:
            with self.subTest(record=r["record"]):
                d = json.loads((RUN / r["record"]).read_text())
                self.assertEqual(projects[r["case"]], r["project"])
                self.assertEqual(r["available"], "no" if d.get("availability") else "yes")
                self.assertEqual(r["request"], Path(r["record"]).stem.split("-")[-1])
                self.assertEqual(r["model"], "Claude Opus 5.6" if "/opus/" in "/" + r["record"]
                                 else "GPT-6.3-Astra")
                if "exits" in d:
                    for side in ("affected", "repaired"):
                        self.assertEqual(d["exits"][side], [int(r[side])] * 2)
                    self.assertEqual(d["xfail"], int(r["xfail"]))
                    self.assertEqual(d["group"], r["group"])
                    self.assertEqual(d["warning"], r["warning"] == "yes")
                if "verdicts" in d:
                    counts = Counter()
                    for node, value in d["verdicts"].items():
                        if value.startswith("check-"):
                            value = d["review"][node].split(".")[0].lower()
                        counts[value if value in ("pass", "both", "catch", "wrong") else "other"] += 1
                else:
                    counts = d["counts"]
                self.assertEqual([int(r[k]) for k in ("catches", "demands", "pass", "both", "other")],
                                 [counts[k] for k in ("catch", "wrong", "pass", "both", "other")])
                self.assertEqual(r["wrong"], str(bool(counts["wrong"])).lower())

    def test_published_counts(self):
        page = (RUN / "README.md").read_text()
        expected = []
        for arm in ("plain", "guide"):
            rows = [r for r in self.rows if r["request"] == arm]
            for model in ("GPT-6.3-Astra", "Claude Opus 5.6"):
                expected.append(totals([r for r in rows if r["model"] == model]))
            expected.append(totals(rows))
        expected.append(totals(self.rows))
        table = [list(map(int, cells.split("|"))) for cells in
                 re.findall(r"^\|[^|]+\|([ 0-9|]+)\|$", page, re.M)]
        self.assertEqual(table, expected)
        cases = len({r["case"] for r in self.rows})
        total, green, _, quiet = expected[-1][:4]
        wrong = sum(r["affected"] == "0" and r["warning"] == "no" and r["wrong"] == "true"
                    for r in self.rows)
        for file in ("README.md", "judging/README.md", "judging/run/README.md", "site/index.html"):
            text = (ROOT / file).read_text()
            if file.endswith("html"):
                text = text.split('class="agent-runs split"')[1].split("</section>")[0]
                text = re.sub("<[^>]+>", "", text)
                numbers = [green, total, cases, quiet]
            else:
                paragraphs = text.split("\n\n")
                text = paragraphs[1] if file == "judging/run/README.md" else next(
                    p.splitlines()[0] if file == "judging/README.md" else p
                    for p in paragraphs if "](judging/run/README.md)" in p or "](run/)" in p)
                numbers = [cases, green, total, quiet]
                if file == "judging/run/README.md":
                    numbers += [wrong, quiet]
            self.assertEqual(list(map(int, re.findall(r"(?<![.\w-])\d+\b", text))), numbers, file)
