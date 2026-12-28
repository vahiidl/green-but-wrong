"""Restore one saved submission and the separate reviews for the offline scorer."""
import csv
import json
from pathlib import Path
import sys


def restore(base, dest):
    index = Path(base).parent.parent / "outcomes.tsv"
    record = Path(base).relative_to(index.parent).as_posix()
    with index.open() as outcomes:
        row, = [r for r in csv.DictReader(outcomes, delimiter="\t") if r["record"] == record]
    data = json.loads(Path(base + ".json").read_text())
    if data.get("availability"):
        raise SystemExit(data["availability"])
    code = "".join(data["final_file"]) if "final_file" in data else Path(base + ".py.txt").read_text()
    decisions = [row["remark"]]
    for node, value in data["verdicts"].items():
        if value in ("check-catch", "check-wrong"):
            label = data["review"][node].split(".")[0].lower()
            decisions.append(label + "\t" + json.dumps(node))
    dest.mkdir()
    (dest / "test_new.py").write_text(code)
    (dest / "decisions.tsv").write_text("\n".join(decisions) + "\n")


if __name__ == "__main__":
    restore(sys.argv[1], Path(sys.argv[2]))
