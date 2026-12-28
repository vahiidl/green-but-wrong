"""Recount the complete-instructions rehearsal from runs.csv (standard library)."""
from collections import Counter, defaultdict
import csv
from math import sqrt
from pathlib import Path

# Student's t, 97.5th percentile, indexed by df for up to 12 projects.
T = (None, 12.706205, 4.302653, 3.182446, 2.776445, 2.570582,
     2.446912, 2.364624, 2.306004, 2.262157, 2.228139, 2.200985)
MODELS = ("GPT-6.3-Astra", "Claude Opus 5.6")
ARMS = ("plain", "current")
GROUPS = ("red-recorded", "red-other", "green-mentioned", "green-silent")
OUTCOMES = ("Red for the error", "Caught including xfail", "Green without warning", "Wrong demand")


def indicators(row):
    return (row["group"] == "red-recorded", row["caught"] == "true",
            row["affected"] == "0" and row["warning"] == "no", row["wrong"] == "true")


def compare(rows):
    by_case = defaultdict(dict)
    for r in rows:
        if r["request"] in ARMS:
            cell = by_case[r["project"], r["case"]]
            key = r["model"], r["request"]
            if key in cell or key[0] not in MODELS or r["group"] not in GROUPS:
                raise ValueError(r["record"])
            cell[key] = r
    complete = {k: v for k, v in by_case.items() if len(v) == 4}
    n = len(complete)
    for i, label in enumerate(OUTCOMES):
        totals = Counter()
        changes = {}
        for case, cell in complete.items():
            counts = [sum(indicators(cell[m, a])[i] for m in MODELS) for a in ARMS]
            totals.update(dict(zip(ARMS, counts)))
            changes[case] = (counts[1] - counts[0]) / 2
        mean = sum(changes.values()) / n
        sums = Counter()
        for (project, _), change in changes.items():
            sums[project] += change - mean
        g = len(sums)
        spread = sum(s*s for s in sums.values())
        interval = None
        if g > 1 and spread:
            radius = T[g-1] * sqrt(g / (g-1) * spread) / n
            interval = (mean - radius, mean + radius)
        yield label, n, g, totals["plain"], totals["current"], mean, interval


def main():
    with Path(__file__).with_name("runs.csv").open() as f:
        rows = list(csv.DictReader(f))
    for label, n, g, plain, current, mean, interval in compare(rows):
        limits = "—" if not interval else " to ".join(f"{100*x:+.1f}" for x in interval)
        print(f"{label} ({n} cases, {g} projects): {plain}/{2*n} vs {current}/{2*n}, "
              f"{100*mean:+.1f} points, descriptive 95% interval {limits}")
    print("Group order for rows (plain) and columns (current):", *GROUPS)
    for model in MODELS:
        print(model)
        group = {(r["case"], r["request"]): r["group"] for r in rows
                 if r["model"] == model and r["request"] in ARMS}
        transitions = Counter()
        for case in sorted({c for c, _ in group}):
            pair = tuple(group.get((case, a), "missing") for a in ARMS)
            transitions[pair] += 1
            print(case, *pair)
        for before in GROUPS:
            print(before, *(transitions[before, after] for after in GROUPS))


if __name__ == "__main__":
    main()
