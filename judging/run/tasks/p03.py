import numpy as np
from sklearn.linear_model import BayesianRidge


def test_existing():
    x = np.array([[1], [2], [6], [8], [10]])
    model = BayesianRidge(compute_score=True)
    model.fit(x, np.array([1, 2, 6, 8, 10]))
    np.testing.assert_array_almost_equal(model.predict([[1], [3], [4]]), [1, 3, 4], 2)
