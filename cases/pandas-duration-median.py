# Fix: https://github.com/pandas-dev/pandas/pull/57957
# pandas affected: 2.3.3 | repaired: 3.0.0
# Wrong value: 1 s
# uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest pandas-duration-median.py
# uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest pandas-duration-median.py

from statistics import median

import pandas as pd


def test_group_median_skips_missing_durations():
    """For whole-second inputs and midpoint, skip missing durations."""
    def grouped(seconds):
        durations = pd.Series(pd.to_timedelta(seconds, unit="s"))
        return durations.groupby(lambda _: 0).median().iloc[0]

    # (1 + 9) / 2 = 5 seconds. Odd whole seconds have exact whole-second midpoints.
    assert grouped([1, 9, None]) == pd.Timedelta(seconds=5)
    # Ignore the gap: halfway between -5 and -1 seconds is -3 seconds.
    assert grouped([-5, None, -1]) == pd.Timedelta(seconds=-3)
    for observed in ([3], [3, 9], [9, 1, 3]):
        expected = pd.Timedelta(seconds=median(observed))
        assert grouped([None, *observed, None]) == expected
