import numpy as np
from sklearn.metrics import median_absolute_error


def test_existing():
    y = np.arange(50)
    np.testing.assert_almost_equal(median_absolute_error(y, y + 1), 1.0)
