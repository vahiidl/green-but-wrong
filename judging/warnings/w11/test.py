import numpy as np
from sklearn.cluster import DBSCAN


def test_result():
    points = np.random.RandomState(0).random((100, 2))
    labels = DBSCAN().fit_predict(points)
    result = np.unique(labels[labels >= 0]).size
    expected = 8
    assert result == expected
