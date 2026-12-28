"""Check the numbers a reader sees against the exported rows."""
import csv
from collections import Counter
from datetime import date, datetime
from pathlib import Path
import re
from statistics import median, stdev
import unittest


ROOT = Path(__file__).resolve().parents[1]
COHORTS = ("original", "v1.0-extra", "after-v1.0")
MISSES = {
    "never tried it": "never tried an input that goes wrong",
    "accepted it": "accepted the wrong number",
    "never looked": "ran the input but never looked at the number",
    "expected or off": "failed as expected or did not run",
}
WORDS = dict(enumerate("zero one two three four five six seven eight nine ten".split()))


def number(n):
    return WORDS.get(n, str(n))


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def prose(path):
    text = re.sub(r"<[^>]*>", "", read(path))
    return re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", text)


with (ROOT / "cases.csv").open(newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source, strict=True))
readme = prose("README.md")
site = prose("site/index.html")
index = prose("cases/README.md")
size = len(rows)
languages = Counter(r["language"] for r in rows)
projects = len({r["project"] for r in rows})
fixes = Counter(r["fix"] for r in rows)
misses = Counter(r["miss"] for r in rows)
counts = [Counter(r["miss"] for r in rows if r["cohort"] == c) for c in COHORTS]
original, extra, later = (sum(c.values()) for c in counts)
first = original + 1  # RidgeCV was withdrawn after v1.0.


class Dataset(unittest.TestCase):
    def test_sources(self):
        names = {r["name"] for r in rows}
        self.assertEqual(len(names), size)
        self.assertEqual(names, {p.stem for p in (ROOT / "cases").glob("*.case")})
        logged = re.findall(r"^([\w-]+) \((?:python|cplusplus|r|julia|fortran)\)$",
                            read("logs/summary.txt"), re.M)
        self.assertCountEqual([r["rule_id"] for r in rows], logged)
        self.assertEqual(set(misses), set(MISSES))
        self.assertEqual(original + extra + later, size)
        for r in rows:
            with self.subTest(case=r["name"]):
                self.assertNotIn(None, r)
                self.assertNotIn(None, r.values())
                self.assertEqual(Path(r["test"]).stem, r["name"])
                self.assertTrue((ROOT / r["test"]).is_file())
                self.assertIn(r["uses_weights"], ("yes", "no"))
                self.assertEqual(bool(r["opened_utc"]), r["report_type"] != "commit")
                for key in ("opened_utc", "closed_utc", "fixed_utc"):
                    if r[key] or key == "fixed_utc":
                        datetime.strptime(r[key], "%Y-%m-%dT%H:%M:%SZ")

    def test_release_intervals(self):
        spans = []
        for r in rows:
            fields = [r[k] for k in ("first_affected", "first_affected_date",
                                     "first_repaired", "first_repaired_date")]
            if any(fields):
                self.assertTrue(all(fields), r["name"])
                spans.append((date.fromisoformat(fields[3]) - date.fromisoformat(fields[1])).days)
        self.assertGreater(min(spans), 0)
        guide = read("docs/data.md")
        self.assertIn(f"For {number(len(spans))} cases", guide)
        self.assertIn(f"**{median(spans):,g} days**", guide)

    def test_totals(self):
        pending = sum(r["awaiting_release"] == "yes" for r in rows)
        for page in (readme, site):
            self.assertIn(f"In {misses['never tried it']} of {size} cases", page)
            self.assertIn(f"All {size} cases", page)
            self.assertEqual(re.findall(r"(\d+) projects", page), [str(projects)])
            self.assertIn(f"{number(pending)} wrong answers", page)
        self.assertRegex(readme.split("\n\n")[1], rf"\b{size} cases\b")
        self.assertIn(f"{len(fixes)} fixes in {projects} projects", readme)
        shared = next(r["fix"] for r in rows if r["rule_id"] == "boost-math-binomial")
        self.assertEqual({r["project"] for r in rows if r["fix"] == shared}, {"Boost.Math"})
        self.assertIn(f"One Boost.Math fix covers {number(fixes[shared])} cases", readme)
        guide = read("docs/data.md")
        by_miss = [len({r["fix"] for r in rows if r["miss"] == m}) for m in MISSES]
        a, b, c, d = by_miss
        self.assertIn(f"links and you get {len(fixes)}.", guide)
        self.assertIn(f"you get {a}, {b}, {c} and {d}", guide)
        self.assertIn(f"adds to {sum(by_miss)}", guide)
        self.assertIn(f"[one Boost.Math repair]({shared})", guide)
        self.assertIn(f"{len(fixes)} fixes across {size} cases in {len(languages)} languages", site)
        breakdown = re.findall(r"(\d+) in (Python|C\+\+|Julia|R|Fortran)", site)
        self.assertCountEqual([(lang, int(n)) for n, lang in breakdown], languages.items())
        self.assertIn(f"original {first + extra} cases", readme)
        self.assertIn(f"later {number(extra)} come from", guide)
        self.assertIn(f"first {original} retained cases", index)
        self.assertIn(f"{number(extra)} more in v1.0", index)
        self.assertIn(f"the {number(extra)} cases added after the first {first}", index)
        self.assertIn(f"{number(later)} since v1.0", index)

    def test_first_example(self):
        test = "pandas-rolling-sem.py"
        header = read("cases/" + test).splitlines()
        commands = [line[2:].replace(test, "cases/" + test)
                    for line in header if line.startswith("# uv run ")]
        self.assertEqual(len(commands), 2)
        instructions = read("README.md").split("## Use a case in your own project")[1].split("##")[0]
        self.assertIn("](cases/README.md)", instructions)
        self.assertIn("two separate empty folders", instructions)
        self.assertIn("two separate empty folders", index)
        entry = next(line for line in read("cases/README.md").splitlines() if f"]({test})" in line)
        columns = entry.strip("|").split("|")
        self.assertIn(f"]({test})", columns[0])
        self.assertIn("[case](pandas-rolling-sem.case)", columns[-1])
        example = next(r for r in rows if r["test"] == "cases/" + test)
        deviation = stdev([0, 1])
        wrong, right = f"{deviation:.4f}", str(deviation / 2**0.5)
        self.assertEqual(example["wrong"], f"{deviation:.6f}")
        self.assertEqual(example["right"], right)
        self.assertEqual(re.findall(r"\*\*(\d+\.\d+)\*\*", readme.split("```")[0]), [wrong, right])
        runs = [line.partition("#") for line in readme.splitlines() if line.startswith("uv run ")]
        self.assertEqual([cmd.strip() for cmd, _, _ in runs], commands)
        self.assertEqual([note.strip() for _, _, note in runs], ["fails: " + wrong, "passes: " + right])
        for label, value in (("Right answer", right), ("pandas returned", wrong), ("Its test expected", wrong)):
            self.assertEqual(re.findall(label + r"\s+([\d.]+)", site), [value, value])

    def test_random_counts(self):
        draws = re.findall(r"^([\w-]+): seed \d+, (\d+) pairs, (\d+) failures",
                           read("random/first-run.txt"), re.M)
        self.assertEqual(len(draws), first)
        failed = sum(int(errors) > 0 for _, _, errors in draws)
        self.assertIn(f"{failed} of our first {first} rules failed", readme)
        pairs, errors = next((int(n), int(e)) for name, n, e in draws if name == "pandas-rolling-sem")
        self.assertIn(f"failed on {errors:,} of {pairs:,} random draws", readme)
        self.assertIn(f"All {pairs:,} draws within", readme)
        self.assertIn(f"pandas-rolling-sem: seed 20261226, repaired version, {pairs} pairs, 0 failures",
                      read("random/corrected-run.txt"))

    def test_input_trial(self):
        trial = sum(r["input_trial"] == "yes" for r in rows)
        self.assertIn(f"suggest inputs for {trial} errors", readme)
        self.assertEqual(re.findall(r"of (\d+) errors", site), [str(trial)] * 2)
        self.assertIn(f"We counted each of {trial} errors", site)
        inputs = prose("judging/first-line/README.md")
        self.assertIn(f"same {trial} cases", inputs)
        self.assertIn(f"We drew {trial} of", inputs)
        with (ROOT / "judging/first-line/recognised.csv").open(newline="", encoding="utf-8") as f:
            recalls = Counter(r["model"] for r in csv.DictReader(f))
        for page in (inputs, site):
            self.assertIn(f"recognise {recalls['astra']} of {trial} errors and Claude {recalls['opus']}",
                          " ".join(page.split()))
        # Count each case once when any of its three inputs exposed the error.
        with (ROOT / "judging/first-line/differences.csv").open(newline="", encoding="utf-8") as f:
            hits = {(r["model"], r["version"], r["case"])
                    for r in csv.DictReader(f) if r["verdict"] == "hit"}
        tally = Counter((model, version) for model, version, case in hits)
        expected = [f"{tally[model, version]}/{trial}" for model in ("astra", "opus")
                    for version in ("1", "2", "3")]
        self.assertEqual(re.findall(r"^\|[^|]*\|[^|]*\| (\d+/\d+) \|", inputs, re.M), expected)

    def test_old_checks(self):
        guide = prose("docs/data.md")
        self.assertIn(f"first {first}, leaving {original}", readme)
        self.assertIn(f"first {first}, leaving {original}", guide)
        self.assertIn(f"of the first {first}** answers and **{extra} of the later {extra}",
                      read("reasons/RESULT.md"))
        self.assertIn(f"| {original} of the first {first} | {extra} more in v1.0 | "
                      f"{later} since v1.0 | All {size} |", guide)
        for label, description in MISSES.items():
            cells = [c[label] for c in counts] + [misses[label]]
            self.assertIn(f"| {description} | " + " | ".join(map(str, cells)) + " |", guide)
            self.assertIn(f"| {description.capitalize()} | {misses[label]} |", readme)
        self.assertRegex(site, rf"\b{misses['never tried it']} of {size} cases had tests that never tried an input")
        for label in list(MISSES)[1:]:
            self.assertRegex(site, rf"\b{misses[label]} {re.escape(MISSES[label])}")
        walls = re.findall(r'class="wall"[^>]*>(.*?)</(?:div|li)>', read("site/index.html"), re.S)
        self.assertEqual([wall.count("</i>") for wall in walls], [misses[label] for label in MISSES])

    def test_retained_edits(self):
        record = read("reasons/trials/README.md")
        retained = {r["rule_id"] for r in rows if r["cohort"] == "original"}
        cases = retained | {"sklearn-ridge-scale"}  # withdrawn after the trials
        edits = [line.split("|") for line in record.splitlines() if ".patch) |" in line]
        passing, shown = set(), set()
        for reader in ("A", "B"):
            trials = {e[1].split("]")[0].strip(" ["): e for e in edits if e[2].strip() == reader}
            self.assertEqual(trials.keys(), cases)
            # The mixed Dask row includes ordinary passes. XPASS is separate.
            passing.update(k for k, e in trials.items() if e[3].strip().endswith("pass"))
            votes = Counter(e[10].strip() for e in trials.values())
            self.assertEqual(votes.keys(), {"shown", "not shown"})
            self.assertIn(f"reader-{reader.lower()}.md) | {votes['shown']} | {votes['not shown']} |", record)
            shown.update(k for k, e in trials.items() if e[10].strip() == "shown")
        self.assertEqual(len(edits), 2 * first)
        self.assertIn(f"In {len(passing)} of the first {first} cases", record)
        exception, = re.findall(r"Both edits for `([^`]+)`", record)
        self.assertEqual(cases - shown, {exception})
        self.assertIn(f"{len(shown)} of the original {first}", record)
        hits = len(shown & retained)
        self.assertIn(f"{hits} of {original}", record)
        self.assertIn(f"In {hits} of those {original} cases", readme)
        self.assertIn(f"In {hits} of the first {original} cases we kept", site)

    def test_verdict_faults(self):
        with (ROOT / "docs/verdict-faults.tsv").open(newline="", encoding="utf-8") as source:
            changes = list(csv.DictReader(source, delimiter="\t", strict=True))
        self.assertEqual([int(r["id"]) for r in changes], list(range(1, 101)))
        self.assertEqual([r["id"] for r in changes if r["after"] == "no effect"], ["41", "67"])
        totals = Counter((r["before"], r["after"]) for r in changes)
        self.assertEqual(totals, {("caught", "caught"): 65, ("missed", "caught"): 33,
                                  ("no effect", "no effect"): 2})
        self.assertIn("65 before and 98 after", read("docs/checker.md"))
