# Fix: https://github.com/numpy/numpy/pull/27549
# numpy affected: 2.1.2 | repaired: 2.1.3
# Wrong value: 0
# uv run --python 3.12 --with numpy==2.1.2 --with pytest pytest numpy-zero-weight.py
# uv run --python 3.12 --with numpy==2.1.3 --with pytest pytest numpy-zero-weight.py

import numpy as np


def test_zeroth_quantile_skips_zero_counts():
    """The inverted CDF starts at the minimum of the expanded sample."""
    # Zero copies of 0 and 1 leave only [2], so the minimum is exactly 2.
    assert np.quantile([0, 1, 2], 0, weights=[0, 0, 1], method="inverted_cdf") == 2

    # Zero copies of -9 leave [7, -3], whose minimum is -3.
    assert np.quantile([7, -9, -3], 0, weights=[1, 0, 1], method="inverted_cdf") == -3

    for counts in ([0, 1], [2, 0, 1], [0, 0, 2, 1]):
        values = np.arange(len(counts))
        minimum = np.quantile(values, 0, weights=counts, method="inverted_cdf")
        assert minimum == np.repeat(values, counts).min()
