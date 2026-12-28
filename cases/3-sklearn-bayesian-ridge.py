# Fix: https://github.com/scikit-learn/scikit-learn/pull/30644
# scikit-learn affected: 1.6.1 | repaired: 1.7.2, 1.8.0
# Wrong value: 0.7179487179487176
# uv run --python 3.12 --with scikit-learn==1.6.1 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest 3-sklearn-bayesian-ridge.py
# uv run --python 3.12 --with scikit-learn==1.7.2 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest 3-sklearn-bayesian-ridge.py

import numpy as np
import pytest
from sklearn.linear_model import BayesianRidge


def test_bayesian_ridge_counts_repeated_rows():
    """Positive integer weights give the same slope as repeating the rows."""
    model = BayesianRidge(max_iter=1, alpha_init=1, lambda_init=1,
                          alpha_1=0, alpha_2=0, lambda_1=0, lambda_2=0)
    model.fit([[-1.], [0.], [1.]], [-1., 1., 1.], sample_weight=np.array([1, 2, 1]))
    # Sxx = Sxy = 2, Syy = 3. Slope and effective dimension start at 2/3.
    # RSS = 3 - 8/3 + 8/9 = 11/9, so lambda = 3/2 and alpha = (4 - 2/3) / RSS.
    # Refit with slope 2 / (2 + lambda / alpha) = 40/51.
    assert model.coef_[0] == pytest.approx(40 / 51, rel=1e-12, abs=0)

    # With default priors and starting values, one update gives a different
    # slope (about 0.805594 on 1.7.2). Compare like settings on both sides.
    weighted = BayesianRidge(max_iter=1).fit(
        [[-1.], [0.], [1.]], [-1., 1., 1.], sample_weight=np.array([1, 2, 1]))
    repeated = BayesianRidge(max_iter=1).fit(
        [[-1.], [0.], [0.], [1.]], [-1., 1., 1., 1.])
    assert weighted.coef_[0] == pytest.approx(repeated.coef_[0], rel=1e-12, abs=0)

    x = np.array([[0.], [1.], [2.], [4.]])
    y = [0., 1., 0., 3.]
    for counts in (np.array([1, 1, 1, 2]), np.array([1, 2, 1, 3])):
        weighted = BayesianRidge(max_iter=2).fit(x, y, sample_weight=counts)
        repeated = BayesianRidge(max_iter=2).fit(x.repeat(counts, axis=0), np.repeat(y, counts))
        # Compare the same number of updates. Allow for rounding in the two fits.
        assert weighted.n_iter_ == repeated.n_iter_ == 2
        assert weighted.coef_[0] == pytest.approx(repeated.coef_[0], rel=1e-9, abs=0)
