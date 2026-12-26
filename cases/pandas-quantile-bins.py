# Fix: https://github.com/pandas-dev/pandas/pull/59409
# pandas affected: 2.3.3 | repaired: 3.0.0
# Wrong value: 1
# uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest pandas-quantile-bins.py
# uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest pandas-quantile-bins.py

import pandas as pd


def test_first_quantile_bin_includes_both_endpoints():
    """For n + 1 equally spaced observations, the first of n bins holds two."""
    # The first cut is at rank (4 - 1) / 3 = 1, so it includes 0 and 1.
    bins = pd.qcut([0, 1, 2, 3], 3, labels=False)
    assert (bins == 0).sum() == 2

    # A single misplaced observation changes this integer count.
    for n, step in [(2, 10), (6, 2), (9, 1)]:
        values = [i * step for i in range(n + 1)]
        labels = pd.qcut(values, n, labels=False)
        assert (labels == 0).sum() == 2
