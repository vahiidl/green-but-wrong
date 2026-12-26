# Fix: https://github.com/scikit-learn/scikit-learn/pull/30743
# scikit-learn affected: 1.6.1 | repaired: 1.7.0
# Wrong value: 0.5
# uv run --python 3.12 --with scikit-learn==1.6.1 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest sklearn-grid-score.py
# uv run --python 3.12 --with scikit-learn==1.7.0 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest sklearn-grid-score.py

import numpy as np
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import GridSearchCV


def test_grid_score_uses_validation_weights():
    """The error of a zero predictor is the weighted mean square of held-out targets."""
    def error(targets, weights):
        zero = DummyRegressor(strategy="constant", constant=0)
        search = GridSearchCV(zero, {}, cv=[([0, 1], [2, 3])],
                              scoring="neg_mean_squared_error", refit=False)
        search.fit(np.arange(4)[:, None], [0, 0, *targets],
                   sample_weight=np.array([1, 1, *weights]))
        return -search.best_score_

    # (1 * 0² + 3 * 1²) / (1 + 3) = 3/4. Only the division can round.
    assert error([0, 1], [1, 3]) == pytest.approx(0.75, rel=1e-12)
    for targets, weights in [([1, 3], [3, 1]), ([3, 0], [1, 1])]:
        expected = np.average(np.square(targets), weights=weights)
        assert error(targets, weights) == pytest.approx(expected, rel=1e-12)
