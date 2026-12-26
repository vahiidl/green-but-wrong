"""Count paired hits only after every numerical difference has a verdict."""
import csv
from collections import Counter

from inputs import HERE, TRIAL
from score import layout, reviewed_pieces


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def key(row):
    return row["case"], row["model"], int(row["version"]), int(row["piece"])


def counts():
    folder, models, versions = layout()
    expected = {key for key, _ in reviewed_pieces(folder, models, versions)}
    rows = read(folder / "scores.csv")
    assert Counter(map(key, rows)) == Counter(expected)
    flagged = {key(r) for r in rows if r["status"] == "flag"}
    verdicts = read(folder / "differences.csv")
    assert Counter(map(key, verdicts)) == Counter(flagged)
    if any(r["verdict"] not in {"hit", "other"} for r in verdicts):
        raise SystemExit("Fill in hit or other for each verdict in differences.csv")
    hits = {key(r) for r in verdicts if r["verdict"] == "hit"}
    recognised = read(folder / "recognised.csv")
    if any(r["model"] not in models or r["case"] not in TRIAL for r in recognised):
        raise SystemExit("Check the case and model names in recognised.csv")
    print(len(expected), "pieces", Counter(r["status"] for r in rows))
    print(len(hits), "hits,", len(flagged - hits), "other differences")
    if folder != HERE:
        print("model request cases any first unrecognised any-unrecognised first-unrecognised")
    for model in models:
        known = {r["case"] for r in recognised if r["model"] == model}
        for version in versions:
            sets = [{n for n, m, v, i in hits if (m, v) == (model, version) and i <= limit}
                    for limit in (3, 1)]
            print(model, version, len(TRIAL), *(len(s) for s in sets),
                  len(TRIAL) - len(known), *(len(s - known) for s in sets))


if __name__ == "__main__":
    counts()
