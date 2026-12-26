import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import permutation_test_score


def test_result():
    features = np.arange(10).reshape(-1, 1)
    targets = [0.5, 1.0, 0.7, 0.6, 1.3, 0.7, 0.3, 0.2, 1.0, 0.3]
    model = DummyRegressor(strategy="constant", constant=0)
    result = permutation_test_score(
        model, features, targets, scoring="neg_mean_squared_error",
        cv=5, n_permutations=999, random_state=0
    )[2].item()
    expected = 1.0
    assert result == expected
