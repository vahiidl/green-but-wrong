"""Recount the published runs and check the numbers a visitor sees."""
from collections import Counter
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "judging/run"
spec = importlib.util.spec_from_file_location("paired", RUN / "paired.py")
paired = importlib.util.module_from_spec(spec)
spec.loader.exec_module(paired)


def totals(rows):
    green = [r for r in rows if r["affected"] == "0"]
    warned = sum(r["warning"] == "yes" for r in green)
    return [len(rows), len(green), warned, len(green) - warned,
            sum(int(r["xfail"]) > 0 for r in green),
            sum(r["group"] == "red-recorded" for r in rows),
            sum(r["caught"] == "true" for r in rows),
            sum(r["group"] == "red-other" for r in rows),
            sum(r["wrong"] == "true" for r in rows)]


class PublishedRuns(unittest.TestCase):
    def test_replay_checks_items_and_only_lifts_actual_marks(self):
        spec = importlib.util.spec_from_file_location("replay", RUN / "replay.py")
        replay = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(replay)
        row = dict(record="trial/item.json", affected="1", repaired="0", xfail="1",
                   group="red-recorded", remark="yes", wrong="false", caught="true")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "trial-item"
            dest.mkdir()
            (dest / "test_new.py").touch()
            for name in ("old.1", "old.2"):
                (dest / name).write_text('xfail\t"a"\nassert\t"b"\n')
            summary = f"{dest} affected=1,1 repaired=0,0 xfail=1 red-recorded remark=yes wrong=false\n"
            items = 'inactive\t"a"\ncheck-catch\t"b"\n'
            normal = subprocess.CompletedProcess([], 0, items, summary)
            lifted = subprocess.CompletedProcess([], 0, items.replace("inactive", "check-catch"), "")
            incomplete = subprocess.CompletedProcess([], 0, 'inactive\t"a"\n', summary)
            reviews = {row["record"]: {"a": "Catch."}}  # b already failed without a mark
            with patch.object(replay, "restore", return_value={"a": "inactive", "b": "check-catch"}), \
                    patch.object(subprocess, "run", side_effect=[normal, lifted, incomplete, lifted]), \
                    patch("sys.stderr"):
                self.assertTrue(replay.check(row, root, root, reviews))
                # Same exit codes and summary, one item lost.
                (dest / "unmarked/test_new.py").unlink()
                (dest / "unmarked").rmdir()
                self.assertFalse(replay.check(row, root, root, reviews))

    @classmethod
    def setUpClass(cls):
        with (RUN / "runs.csv").open() as f:
            cls.rows = list(csv.DictReader(f))

    def test_records(self):
        with (ROOT / "cases.csv").open() as f:
            projects = {r["name"]: r["project"] for r in csv.DictReader(f)}
        reviews = json.loads((RUN / "xfail.json").read_text())
        self.assertEqual(set(reviews), {r["record"] for r in self.rows
                                        if r["available"] == "yes" and int(r["xfail"])})
        plain = {r["case"]: json.loads((RUN / r["record"]).read_text())["request"]
                 for r in self.rows if r["request"] == "plain"}
        self.assertEqual(len(plain), 26)
        self.assertEqual(Counter(r["request"] for r in self.rows), dict(plain=51, guide=12, current=49))
        self.assertEqual(len({r["record"] for r in self.rows}), 112)
        self.assertEqual(len({(r["case"], r["model"], r["request"]) for r in self.rows}), 112)
        for r in self.rows:
            with self.subTest(record=r["record"]):
                d = json.loads((RUN / r["record"]).read_text())
                if r["request"] == "current":
                    prefix = plain[r["case"]] + "\n\n"
                    self.assertTrue(d["request"].startswith(prefix))
                    self.assertEqual(hashlib.sha256(d["request"][len(prefix):].encode()).hexdigest(),
                                     "c5409ae6da6f5dcceb5736fd86783161efcbf08ef729b326821159b14a3bbbc3")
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
                    extra = reviews.get(r["record"], {})
                    for node, decision in extra.items():
                        self.assertEqual(d["verdicts"][node], "inactive")
                        self.assertTrue(decision.startswith(("Catch.", "Other.")))
                    caught = int(r["catches"]) > 0 or any(v.startswith("Catch.") for v in extra.values())
                    self.assertEqual(r["caught"], str(caught).lower())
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

    def test_file_comparison(self):
        def run(*args):
            return subprocess.check_output([sys.executable, *args], cwd=RUN, text=True)
        for arm, words in (("plain", 90), ("current", 499), ("existing", 233)):
            prompt = run("-c", f"from collect import request; print(request('variance', '{arm}'))")
            self.assertEqual(len(prompt.split()), words)
            if arm == "plain":
                plain = prompt.rstrip("\n")
            else:
                self.assertTrue(prompt.startswith(plain + "\n\n"))
        lengths = run("length.py")
        for value in ("6.04 of 32", "13.19 of 32", "1613 31.5", "1687 30.0"):
            self.assertIn(value, lengths)

    def test_paired_cases(self):
        # Four complete cases, two in one project. The fifth lacks one cell.
        rows = []
        for i, project in enumerate("AABCD"):
            for model in paired.MODELS:
                for arm in paired.ARMS:
                    rows.append(dict(case=i, project=project, model=model, request=arm,
                                     group="green-silent", warning="no", affected="0", wrong="false",
                                     caught=str(i < 2 and arm == "current").lower()))
        results = list(paired.compare(rows[:-1]))
        self.assertEqual(results[1][1:6], (4, 3, 0, 4, .5))
        self.assertAlmostEqual(results[1][-1][1], .5 + .375 * 4.302653)
        self.assertIsNone(results[2][-1])

    def test_published_counts(self):
        page = (RUN / "README.md").read_text()
        expected = []
        for arm in ("plain", "current", "guide"):
            rows = [r for r in self.rows if r["request"] == arm]
            for model in paired.MODELS:
                expected.append(totals([r for r in rows if r["model"] == model]))
            expected.append(totals(rows))
        earlier = [r for r in self.rows if r["request"] != "current"]
        expected.append(totals(earlier))
        table = [list(map(int, cells.split("|"))) for cells in
                 re.findall(r"^\|[^|]+\|([ 0-9|]+)\|$", page, re.M)]
        self.assertEqual(table, expected)
        for label, n, g, plain, current, mean, interval in paired.compare(self.rows):
            self.assertEqual((n, g), (22, 12))
            limits = " to ".join(f"{100*x:+.1f}" for x in interval) if interval else "—"
            self.assertIn(f"| {label} | {plain} | {current} | {100*mean:+.1f} | {limits} |", page)
        cases = len({r["case"] for r in earlier})
        total, green, _, quiet = expected[-1][:4]
        # A message can mention the error and still endorse it.
        silent = sum(r["group"] == "green-silent" for r in earlier)
        self.assertEqual(quiet - silent, 2)
        hidden = [r for r in earlier if r["affected"] == "0" and r["caught"] == "true"]
        self.assertTrue(all(int(r["xfail"]) > 0 for r in hidden))
        red, caught = expected[-1][5:7]
        self.assertEqual(red + len(hidden), caught)
        self.assertIn(f"adds {len(hidden)} catches", page)
        _, n, _, before, after, *_ = list(paired.compare(self.rows))[1]
        for file in ("README.md", "judging/README.md", "site/index.html"):
            text = (ROOT / file).read_text()
            if file.endswith("html"):
                text = text.split('class="agent-runs split"')[1].split("</section>")[0]
                text = re.sub("<[^>]+>", "", text)
                numbers = [green, total, n, after, 2*n, before, 2*n]
            else:
                paragraphs = text.split("\n\n")
                text = next(p.splitlines()[0] if file == "judging/README.md" else p
                            for p in paragraphs if "](judging/run/README.md)" in p or "](run/)" in p)
                numbers = [cases, green, total, quiet]
                if file == "README.md":
                    numbers.append(expected[-1][6])
                    matched = next(p for p in paragraphs if "](judging/run/)" in p)
                    self.assertEqual(list(map(int, re.findall(r"\b\d+\b", matched))),
                                     [n, before, 2*n, after, 2*n])
                if file == "judging/README.md":
                    numbers += [before, 2*n, after, 2*n]
            self.assertEqual(list(map(int, re.findall(r"(?<![.\w-])\d+\b", text))), numbers, file)
