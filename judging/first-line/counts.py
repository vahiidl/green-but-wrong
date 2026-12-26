"""Count paired hits only after every numerical difference has a verdict."""
import csv
from collections import Counter

from inputs import HERE, TRIAL
from score import answers, pieces


def read(name):
    with (HERE / name).open() as f:
        yield from csv.DictReader(f)


def key(row):
    return row["case"], row["model"], int(row["version"]), int(row["piece"])


def counts():
    expected = {(name, model, version, i)
                for name, model, version, path in answers()
                for i, _ in enumerate(pieces(path.read_text()), 1)}
    rows = list(read("scores.csv"))
    assert Counter(map(key, rows)) == Counter(expected)
    flagged = {key(r) for r in rows if r["status"] == "flag"}
    verdicts = list(read("differences.csv"))
    assert Counter(map(key, verdicts)) == Counter(flagged)
    assert all(r["verdict"] in {"hit", "other"} for r in verdicts)
    hits = {key(r) for r in verdicts if r["verdict"] == "hit"}
    print(len(expected), "pieces", Counter(r["status"] for r in rows))
    print(len(hits), "hits,", len(flagged - hits), "other differences")
    for model in ("astra", "opus"):
        known = {r["case"] for r in read("recognised.csv") if r["model"] == model}
        assert known <= set(TRIAL)
        for version in (1, 2, 3):
            sets = [{n for n, m, v, i in hits if (m, v) == (model, version) and i <= limit}
                    for limit in (3, 1)]
            print(model, version, len(TRIAL), *(len(s) for s in sets),
                  len(TRIAL) - len(known), *(len(s - known) for s in sets))


if __name__ == "__main__":
    counts()
