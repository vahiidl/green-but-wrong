"""Read the raw logs, print one table and fail if a pinned result changed."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

LOGS = Path("logs")


def outcomes(name):
    result = {}
    for case in ET.parse(LOGS / f"{name}.xml").iter("testcase"):
        tags = {child.tag for child in case}
        state = "failed" if tags & {"failure", "error"} else "skipped" if "skipped" in tags else "passed"
        result[f"{case.get('classname')}::{case.get('name')}"] = state
    return result


def count(result, state):
    return sum(value == state for value in result.values())


ok = True


def expect(condition, text):
    global ok
    ok &= condition
    print(("as expected  " if condition else "UNEXPECTED   ") + text)


for state, mean in (("buggy", "6.818181818181818"), ("fixed", "1.0")):
    line = (LOGS / f"repro-xarray-{state}.log").read_text().splitlines()[1]
    expect(line.endswith(f"mean {mean}"), f"xarray {state}: {line}")
for state in ("buggy", "fixed"):
    own = outcomes(f"own-tests-xarray-{state}")
    expect(
        count(own, "failed") == 0 and count(own, "passed") > 0,
        f"xarray's own test_weighted.py, {state}: {count(own, 'passed')} passed, "
        f"{count(own, 'failed')} failed, {count(own, 'skipped')} skipped",
    )
FAILURES = {
    "xarray-buggy": 4, "xarray-fixed": 0, "pandas-buggy": 1, "pandas-fixed": 0,
    "sklearn-buggy": 2, "sklearn-mid": 1, "sklearn-fixed": 0,
}
for name, wanted in FAILURES.items():
    rule = outcomes(f"rule-{name}")
    failed = count(rule, "failed")
    expect(bool(rule) and failed == wanted, f"rule check {name}: {failed} of {len(rule)} tests failed")

print("\nAgent-written tests. A catch fails before the fix and passes after it.")
runs = sorted(path.name[: -len("-buggy.xml")] for path in (LOGS / "agent").glob("*-buggy.xml"))
for run in runs:
    buggy, fixed = outcomes(f"agent/{run}-buggy"), outcomes(f"agent/{run}-fixed")
    caught = [t for t, s in buggy.items() if s == "failed" and fixed.get(t) == "passed"]
    print(
        f"{run:10} {'CAUGHT' if caught else 'missed':7} {len(buggy):4} tests, "
        f"{len(caught)} catch it, {count(buggy, 'failed')} fail before, {count(fixed, 'failed')} fail after"
    )
sys.exit(not ok)
