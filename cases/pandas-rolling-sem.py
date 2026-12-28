# Report: https://github.com/pandas-dev/pandas/issues/63180
# Fix: https://github.com/pandas-dev/pandas/pull/63181
# pandas affected: 2.3.3 | repaired: 3.0.0
# Wrong value: 0.7071067811865476
# uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest pandas-rolling-sem.py
# uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest pandas-rolling-sem.py

from math import sqrt
from statistics import stdev

import pandas as pd
import pytest


def test_rolling_sem_uses_observation_count():
    """With ddof=1 and just one full window, the standard error is the sample deviation over sqrt(n)."""
    # Deviations of ±1/2 give sqrt((1/4 + 1/4) / (2 - 1) / 2) = 1/2.
    # Allow for rounding in the double-precision variance and square root.
    assert pd.Series([0, 1]).rolling(2).sem().iloc[-1] == pytest.approx(0.5, rel=1e-12, abs=0)

    # Keep the tolerance relative. An absolute 1e-12 would hide the error
    # for [0, 1e-13]. Equal readings give exactly zero here.
    for values in ([2, 2], [0, 1, 3], [2, 0, 2, -1]):
        n = len(values)
        sem = pd.Series(values).rolling(n).sem().iloc[-1]
        assert sem == pytest.approx(stdev(values) / sqrt(n), rel=1e-12, abs=0)
