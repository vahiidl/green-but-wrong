"""Pick the warnings from the two readers' lists, as judging/PLAN.md says.

python3 judging/select_warnings.py > judging/selected.csv

Prints the counts to standard error. Newest first, at most 4 per project and
side, 12 per side, only where both readers gave the same decision and both saw
a small call. The label is a number in random order that says nothing of the side.
"""
import csv
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent


def read(name):
    with open(HERE / name) as file:
        return {
            (row["repository"], int(row["issue"].rsplit("/", 1)[-1])): row
            for row in csv.DictReader(file)
        }


candidates, one, two = map(read, ("candidates.csv", "reader-1.csv", "reader-2.csv"))
excluded = read("excluded.csv")
collected = "\n".join(p.read_text() for p in (HERE.parent / "cases").glob("*.case"))

both = one.keys() & two.keys()
pairs = Counter((one[i]["decision"], two[i]["decision"]) for i in both)
print(f"read by both {len(both)}, same decision {sum(n for (a, b), n in pairs.items() if a == b)}", file=sys.stderr)
for (a, b), count in pairs.most_common():
    print(f"{count:4} {a} / {b}", file=sys.stderr)

picked = []
for side in ("real", "false alarm"):
    agreed = [
        i for i in both
        if i not in excluded
        and one[i]["decision"] == two[i]["decision"] == side
        and one[i]["small call possible"] == two[i]["small call possible"] == "yes"
        and f"{i[0]}/issues/{i[1]}\n" not in collected
    ]
    agreed.sort(key=lambda i: (candidates[i]["created"], i[1]), reverse=True)
    per_project = Counter()
    chosen = []
    for issue in agreed:
        if per_project[issue[0]] < 4 and len(chosen) < 12:
            per_project[issue[0]] += 1
            chosen.append(issue)
    print(f"{side}: agreed {len(agreed)}, chosen {len(chosen)} {dict(per_project)}", file=sys.stderr)
    picked += [(issue, side) for issue in chosen]

# Labels given earlier stay. Replacements get the next free numbers.
labels = {}
if (HERE / "labels.csv").exists():
    labels = {i: row["label"] for i, row in read("labels.csv").items()}
random.Random(20261226).shuffle(picked)
free = max((int(label[1:]) for label in labels.values()), default=0)
for issue, _ in picked:
    if issue not in labels:
        free += 1
        labels[issue] = f"w{free:02}"
picked.sort(key=lambda item: labels[item[0]])
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["label", "repository", "issue", "created", "side"])
for (repository, issue), side in picked:
    out.writerow([labels[repository, issue], repository, issue, candidates[repository, issue]["created"], side])
