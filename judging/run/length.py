"""Compare pytest item counts in the 22 pairs of rehearsal cases."""
import csv
import json
from collections import Counter
from math import comb
from pathlib import Path
from statistics import median

from paired import MODELS, ARMS

ROOT = Path(__file__).parent


def items(row):
    return sum(int(row[key]) for key in ("pass", "catches", "demands", "both", "other"))


def chance(row, reviews, k):
    """Probability that a uniform subset of k items contains any verified catch."""
    n = items(row)
    hits = int(row["catches"]) + sum(x.startswith("Catch.")
                                     for x in reviews.get(row["record"], {}).values())
    if bool(hits) != (row["caught"] == "true"):
        raise ValueError(row["record"])
    return 1 - comb(n - hits, k) / comb(n, k)


def main():
    with (ROOT / "runs.csv").open() as f:
        cells = {(r["case"], r["model"], r["request"]): r for r in csv.DictReader(f)}
    reviews = json.loads((ROOT / "xfail.json").read_text())
    cases = sorted(c for c in {k[0] for k in cells}
                   if all((c, m, a) in cells for m in MODELS for a in ARMS))
    pairs = [tuple(cells[c, m, a] for a in ARMS) for c in cases for m in MODELS]
    print("Items with instructions minus plain, by sign:",
          Counter((b > a) - (b < a) for a, b in (tuple(map(items, p)) for p in pairs)))
    for i, arm in enumerate(ARMS):
        print(arm)
        for label, group in [("both", pairs)] + [(m, [p for p in pairs if p[0]["model"] == m])
                                                 for m in MODELS]:
            sizes = [items(p[i]) for p in group]
            print(label, "total and median", sum(sizes), median(sizes))
        for label, group in [
                ("no longer with instructions", [p for p in pairs if items(p[1]) <= items(p[0])]),
                ("longer with instructions", [p for p in pairs if items(p[1]) > items(p[0])]),
                ("1–10", [p for p in pairs if 1 <= items(p[i]) <= 10]),
                ("11–30", [p for p in pairs if 11 <= items(p[i]) <= 30]),
                ("31+", [p for p in pairs if items(p[i]) > 30])]:
            print(label, sum(p[i]["caught"] == "true" for p in group), "of", len(group))
        print("Red for the error and green after repair",
              sum(p[i]["group"] == "red-recorded" and p[i]["repaired"] == "0" for p in pairs))
        public = [p for p in pairs if all(r["available"] == "yes" for r in p)]
        expected = sum(chance(p[i], reviews, min(10, *map(items, p))) for p in public)
        print(f"Equal-size draw, expected catches {expected:.2f} of {len(public)}")


if __name__ == "__main__":
    main()
