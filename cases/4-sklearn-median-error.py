# Fix: https://github.com/scikit-learn/scikit-learn/pull/30787
# scikit-learn affected: 1.6.1, 1.7.2 | repaired: 1.8.0
# Wrong value: 1
# uv run --python 3.12 --with scikit-learn==1.7.2 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest 4-sklearn-median-error.py
# uv run --python 3.12 --with scikit-learn==1.8.0 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest 4-sklearn-median-error.py

import pytest
from sklearn.metrics import median_absolute_error


def test_equal_weights_keep_the_midpoint_median():
    """Uniform positive weights preserve the unweighted median absolute error."""
    # The two errors straddle their median, (1 + 2) / 2 = 1.5.
    # Half steps are exact. Allow only small weight normalization errors.
    pair = median_absolute_error([0, 0], [1, 2], sample_weight=[1, 1])
    assert pair == pytest.approx(1.5, rel=1e-9)

    for errors in ([3], [3, 1, 2], [3, 1, 3, 2]):
        truth = [0] * len(errors)
        weighted = median_absolute_error(truth, errors, sample_weight=[1] * len(errors))
        assert weighted == pytest.approx(median_absolute_error(truth, errors), rel=1e-9)
