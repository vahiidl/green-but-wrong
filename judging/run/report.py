"""Turn pytest events into a sorted list. Only used after submission."""
import json
import sys
import pytest
from pytest import hookimpl

rows = {}
unmark = sys.argv[1:] == ["--runxfail"]


@hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    key = item.nodeid
    # A successful teardown must not overwrite an expected failure.
    if report.when == "teardown" and report.passed:
        return
    if report.skipped and hasattr(report, "wasxfail"):
        rows[key] = "xfail"
    elif report.skipped or (not unmark and (hasattr(report, "wasxfail") or item.get_closest_marker("xfail"))):
        rows[key] = "inactive"
    elif report.failed:
        assertion = call.excinfo and call.excinfo.errisinstance(AssertionError)
        rows[key] = "assert" if assertion and call.when == "call" else "error"
    elif report.when == "call":
        rows[key] = "pass"


status = pytest.main(["-q", "-p", "no:cacheprovider", *sys.argv[1:]], plugins=[sys.modules[__name__]])
if status not in (0, 1) or not rows:
    sys.exit(2)
print("===OUTCOMES===")
for node, value in sorted(rows.items()):
    print(value, json.dumps(node, ensure_ascii=True), sep="\t")
sys.exit(status)
