"""Rule: a value that has left the window must not affect the rolling variance."""
from itertools import product

import numpy as np
import pandas as pd

from science_rules import Rule, assert_rule


def compute(case):
    earlier, window = case
    n = len(window)
    with_past = pd.Series([earlier, *window]).rolling(n).var().iloc[-1]
    alone = pd.Series(list(window)).rolling(n).var().iloc[-1]
    return with_past, alone


def explain(case, result, reference):
    earlier, window = case
    return (
        f"  window {list(window)}\n"
        f"  with {earlier:g} just before the window: variance = {result}\n"
        f"  window on its own: variance = {reference}"
    )


# Rounding is expected after a large value, so only errors above 0.1% count.
RULE = Rule(
    "window-locality",
    "a value that has left the window must not affect the rolling variance",
    compute,
    explain,
    rtol=1e-3,
)


def cases():
    for n in (2, 3, 4):
        for exponent in range(0, 13):
            for window in product((1.0, 2.0, 4.0), repeat=n):
                if len(set(window)) > 1:
                    yield 10.0**exponent, window


def test_past_values_do_not_leak_into_window():
    assert_rule(RULE, cases())
