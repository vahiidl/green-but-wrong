"""Score committed replies using selected.csv or a warning,side file with verdict strings."""

import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
from random import Random
import re
from statistics import mean, quantiles

from run import (FALSE, MODELS, REAL, ROOT, SEED, VERSIONS, check_manifest,
                 jobs, manifest, prompts, read_answer, warnings)


def compare(projects, gains, repeats):
    """gains holds the change in number right for each warning."""
    clusters = defaultdict(list)
    for label, gain in gains.items():
        clusters[projects[label]].append(gain)
    groups = [(sum(values), len(values) * repeats) for values in clusters.values()]
    total = sum(gains.values())
    count = len(gains) * repeats

    # Keep every warning in a sampled project, including repeated draws of it.
    rng = Random(SEED)
    draws = []
    for _ in range(10_000):
        sample = rng.choices(groups, k=len(groups))
        hits, sizes = zip(*sample)
        draws.append(100 * sum(hits) / sum(sizes))
    cuts = quantiles(draws, n=40, method="inclusive")
    low, high = cuts[0], cuts[-1]

    # Two-sided, including ties. Use integer counts for exact comparisons.
    extremes = 0
    for signs in product((-1, 1), repeat=len(groups)):
        flipped = sum(sign * group[0] for sign, group in zip(signs, groups))
        extremes += abs(flipped) >= abs(total)
    p = extremes / (2 ** len(groups))
    return dict(points=100 * total / count, interval95=[low, high], p=p,
                passes=10 * total >= count and low > 0 and p < 0.05)


def project_score(projects, sides):
    """Best possible fixed verdict per project, fitted on these same warnings."""
    counts = defaultdict(Counter)
    for label, side in sides.items():
        counts[projects[label]][side] += 1
    return sum(max(c.values()) for c in counts.values()) / len(sides)


def version_score(sides, replies):
    hits = dict.fromkeys(sides, 0)
    dismissed = accepted = unreadable = recognised = 0
    confidence = {True: [], False: []}
    for label, answer in replies:
        if answer is None:
            unreadable += 1
            continue
        right = answer["verdict"] == sides[label]
        hits[label] += right
        confidence[right].append(answer["confidence"])
        recognised += answer["recognised"] == "yes"
        if not right:
            dismissed += sides[label] == REAL
            accepted += sides[label] == FALSE
    repeats, remainder = divmod(len(replies), len(sides))
    if remainder or not repeats or set(Counter(w for w, _ in replies).values()) != {repeats}:
        raise ValueError("Incomplete version")
    all_conf = confidence[True] + confidence[False]
    return hits, dict(
        answers=len(replies), right=sum(hits.values()),
        accuracy=mean(n / repeats for n in hits.values()),
        real_errors=sum(v == REAL for v in sides.values()) * repeats,
        real_errors_dismissed=dismissed,
        false_alarms=sum(v == FALSE for v in sides.values()) * repeats,
        false_alarms_accepted=accepted,
        unreadable_wrong=unreadable, recognised=recognised,
        confidence=mean(all_conf) if all_conf else None,
        confidence_right=mean(confidence[True]) if confidence[True] else None,
        confidence_wrong=mean(confidence[False]) if confidence[False] else None,
    )


def evaluate(projects, sides, answers, models):
    hits, scores = {}, {}
    for version in VERSIONS:
        rows = [(label, answer) for (label, v, model, _), answer in answers.items()
                if label in sides and v == version and model in models]
        hits[version], scores[version] = version_score(sides, rows)
    comparisons = {}
    for other in ("test", "free"):
        gains = {w: hits["facts"][w] - hits[other][w] for w in sides}
        comparisons[other] = compare(projects, gains, 3 * len(models))
    helps = comparisons["test"]["passes"]
    return dict(versions=scores, facts_minus_test=comparisons["test"],
                facts_minus_free=comparisons["free"],
                facts_help="shown" if helps else "not shown",
                format_helps="shown" if helps and comparisons["free"]["passes"] else "not shown")


def report(projects, sides, answers):
    if (set(projects) != set(sides) or not sides
            or not set(sides.values()) <= {REAL, FALSE}):
        raise ValueError("Each warning needs exactly one known side")
    expected = jobs(product(sides, VERSIONS))
    if set(expected) != set(answers):
        raise ValueError("Missing or unexpected answers")
    recognised = {w for (w, v, _, _), a in answers.items()
                  if v != "facts-only" and a and a["recognised"] == "yes"}
    result = {"recognised_warnings": sorted(recognised)}
    for name, exclude in (("all", set()), ("without_recognised", recognised)):
        selected = {w: v for w, v in sides.items() if w not in exclude}
        if not selected:
            result[name] = {"warnings": 0}
            continue
        result[name] = dict(
            warnings=len(selected), projects=len({projects[w] for w in selected}),
            project_only_max_accuracy=project_score(projects, selected),
            pooled=evaluate(projects, selected, answers, MODELS),
            by_model={m: evaluate(projects, selected, answers, [m]) for m in MODELS},
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sides", type=Path)
    args = parser.parse_args()
    with args.sides.open(newline="") as file:
        rows = list(csv.DictReader(file))
    if rows and "label" in rows[0] and "warning" not in rows[0]:
        verdict = {"real": REAL, "false alarm": FALSE}
        sides = {r["label"]: verdict[r["side"]] for r in rows}
    else:
        sides = {r["warning"]: r["side"] for r in rows}
    if len(sides) != len(rows):
        raise ValueError("Duplicate warning")
    folder = ROOT / "raw"
    saved = json.loads((folder / "manifest.json").read_text())
    commit = saved["text_commit"]
    include = saved["existing_tests"]
    if not re.fullmatch("[0-9a-f]{40}", commit) or not isinstance(include, bool):
        raise ValueError("Invalid trial settings")
    # The commit identifies the original source. The hashes verify the archived copies.
    check_manifest(folder, manifest(prompts(None, include), commit, include))
    projects = {label: name for label, (name, _) in warnings().items()}
    answers = {job: read_answer(folder, job)
               for job in jobs(product(projects, VERSIONS))}
    result = report(projects, sides, answers)
    print(json.dumps(dict(text_commit=commit, existing_tests=include, **result), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as error:
        raise SystemExit(f"Scoring stopped ({type(error).__name__}). Diagnostics withheld for privacy.") from None
