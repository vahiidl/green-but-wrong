import numpy as np
from scipy.spatial.distance import cdist


def test_existing():
    x = np.ones((2, 6), dtype=bool)
    np.testing.assert_equal(cdist(x[:1], x[:1], "yule"), [[0.]])
