import numpy as np
from scipy.stats import tmin


def test_existing():
    x = np.arange(10)
    assert tmin(x) == 0
    assert tmin(x, lowerlimit=0, inclusive=False) == 1
    x = x.reshape(5, 2)
    np.testing.assert_equal(tmin(x, lowerlimit=0, inclusive=False), [2, 1])
    np.testing.assert_equal(tmin(x, axis=1), [0, 2, 4, 6, 8])
    assert tmin(x, axis=None) == 0
