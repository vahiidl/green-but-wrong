# Fix: https://github.com/pandas-dev/pandas/pull/63048
# pandas affected: 2.3.3 | repaired: 3.0.0
# Wrong value: 0.3294270831781129 on x86-64, 0.33047904578658444 on Apple silicon in our runs
# uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest 2-pandas-rolling-variance.py
# uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest 2-pandas-rolling-variance.py

import pandas as pd
import pytest


def test_rolling_variance_forgets_expired_readings():
    """One earlier reading outside a short trailing window cannot affect its sample variance."""
    readings = pd.Series([1e7, 1, 2, 1])
    # Mean 4/3 gives (1/9 + 4/9 + 1/9) / (3 - 1) = 1/3.
    # Allow 0.1% for cancellation. That is enough for the readings here.
    assert readings.rolling(3).var().iloc[-1] == pytest.approx(1 / 3, rel=1e-3, abs=0)

    # Mean 3: (1 + 1) / 1 = 2. Mean 9/4: (25 + 49 + 1 + 1) / 16 / 3 = 19/12.
    # Mean 2: (4 + 1 + 1) / 2 = 3.
    for earlier, window, variance in [
        (10, [2, 4], 2),
        (1e8, [1, 4, 2, 2], 19 / 12),
        (1e12, [4, 1, 1], 3),
    ]:
        full = pd.Series([earlier, *window]).rolling(len(window)).var()
        assert full.iloc[-1] == pytest.approx(variance, rel=1e-3, abs=0)

    # Only one earlier reading is tried. After several large ones pandas can still be
    # wrong: https://github.com/pandas-dev/pandas/issues/72910
