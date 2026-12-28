"""One fixed library adapter. Only the six typed calls in quote/checks.py can run."""
import json
from pathlib import Path
import sys

sys.path[:0] = ["/packages", "/"]
from checks import CASES, check, run


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def triples(path, fn):
    try:
        rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        sys.exit(f"{path.name}: expected UTF-8 JSON with no repeated keys")
    if type(rows) is not list or len(rows) != 3:
        sys.exit(f"{path.name}: need exactly three entries")
    for pos, row in enumerate(rows, 1):
        where = f"{path.name} entry {pos}"
        if type(row) is not dict or set(row) != {"input", "expected", "reason"}:
            sys.exit(f"{where}: need input, expected and reason only")
        reason = row["reason"]
        if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
            sys.exit(f"{where}: give a reason of 1 to 500 characters")
        status, value = run(fn, row)
        if status == "unusable":
            sys.exit(f"{where}: invalid input or expected result, or call failed. Check the task fields and types")
        print(status, value, json.dumps(row, sort_keys=True, allow_nan=False), sep="\t")


name, side = sys.argv[1:]
fn, error, ordinary = CASES[name]
for label, (args, expected) in (("error", error), ("ordinary", ordinary)):
    status, _ = check(fn(*args), expected)
    if status != ("miss" if side == "old" and label == "error" else "match"):
        sys.exit(f"{name}: {label} control failed on {side}")
for arm in ("plain", "guide"):
    triples(Path(f"/{name}-{arm}.json"), fn)
