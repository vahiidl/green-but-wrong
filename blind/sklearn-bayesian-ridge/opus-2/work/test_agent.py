"""Tests for sklearn.linear_model.BayesianRidge.

Expected values are derived independently of the implementation: explicit matrix
inverses for the posterior, the density of ``y`` under the marginal Gaussian for
the evidence, and finite differences for its stationarity.

Tests marked ``xfail(strict=True)`` assert correct behaviour which scikit-learn
1.6.1 does not deliver. They will fail loudly (XPASS) once it is fixed.
"""

import numpy as np
import pytest
import scipy.sparse as sp
from numpy.testing import assert_allclose, assert_array_equal
from scipy.stats import multivariate_normal

from sklearn.base import clone
from sklearn.exceptions import DataConversionWarning, NotFittedError
from sklearn.linear_model import BayesianRidge, Ridge

FLAT = dict(alpha_1=0, alpha_2=0, lambda_1=0, lambda_2=0)
TIGHT = dict(tol=1e-10, max_iter=10_000)

# n > p, n == p and n < p: the implementation branches on n_samples > n_features
SHAPES = [(40, 4), (6, 6), (8, 15)]


def make_data(n_samples=40, n_features=4, noise=0.5, seed=0):
    rng = np.random.RandomState(seed)
    X = rng.normal(size=(n_samples, n_features)) + 1.5
    y = X @ rng.normal(size=n_features) + 3.0 + noise * rng.normal(size=n_samples)
    return X, y


def posterior(X, y, alpha, lambda_):
    """Textbook posterior N(mean, cov) of the weights, without intercept."""
    cov = np.linalg.inv(lambda_ * np.eye(X.shape[1]) + alpha * X.T @ X)
    return alpha * cov @ X.T @ y, cov


def log_evidence(X, y, alpha, lambda_, a1=0.0, a2=0.0, l1=0.0, l2=0.0):
    """log N(y | 0, I/alpha + XX'/lambda) plus unnormalised Gamma log-priors."""
    cov = np.eye(len(y)) / alpha + X @ X.T / lambda_
    return (
        multivariate_normal(np.zeros(len(y)), cov).logpdf(y)
        + a1 * np.log(alpha)
        - a2 * alpha
        + l1 * np.log(lambda_)
        - l2 * lambda_
    )


# --------------------------------------------------------------------------
# Posterior mean and covariance
# --------------------------------------------------------------------------


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_coef_is_posterior_mean(shape, fit_intercept):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    if fit_intercept:
        Xc, yc = X - X.mean(axis=0), y - y.mean()
        assert_allclose(model.intercept_, y.mean() - X.mean(axis=0) @ model.coef_)
        assert_allclose(model.X_offset_, X.mean(axis=0))
    else:
        Xc, yc = X, y
        assert model.intercept_ == 0.0
        assert_array_equal(model.X_offset_, np.zeros(shape[1]))
    mean, _ = posterior(Xc, yc, model.alpha_, model.lambda_)
    assert_allclose(model.coef_, mean, rtol=1e-6, atol=1e-8)
    assert_array_equal(model.X_scale_, np.ones(shape[1]))


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize(
    "shape",
    [
        (40, 4),
        (6, 6),
        pytest.param(
            (8, 15),
            marks=pytest.mark.xfail(
                strict=True,
                reason="thin SVD drops the prior variance 1/lambda_ in the null "
                "space of X, so sigma_ is too small when n_samples < n_features",
            ),
        ),
    ],
)
def test_sigma_is_posterior_covariance(shape, fit_intercept):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    Xc = X - X.mean(axis=0) if fit_intercept else X
    _, cov = posterior(Xc, y, model.alpha_, model.lambda_)
    assert_allclose(model.sigma_, cov, rtol=1e-6, atol=1e-8)


def test_matches_ridge_with_equivalent_penalty():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    ridge = Ridge(alpha=model.lambda_ / model.alpha_).fit(X, y)
    assert_allclose(model.coef_, ridge.coef_)
    assert_allclose(model.intercept_, ridge.intercept_)


def test_duplicated_features_share_weight():
    X, y = make_data(n_features=2)
    model = BayesianRidge().fit(np.hstack([X, X]), y)
    assert_allclose(model.coef_[:2], model.coef_[2:], rtol=1e-6)


# --------------------------------------------------------------------------
# Hyper-parameter updates
# --------------------------------------------------------------------------


def test_single_iteration_by_hand():
    # X'X = 2, X'y = 4, alpha = 2, lambda = 4:
    #   posterior mean = 2 * 4 / (4 + 2 * 2) = 1
    #   residuals (1, 1, 1), rmse = 3
    #   gamma = 2 * 2 / (4 + 2 * 2) = 1/2
    #   lambda = (1/2 + 2 * 1) / (1 + 2 * 2) = 1/2
    #   alpha = (3 - 1/2 + 2 * 3) / (3 + 2 * 4) = 17/22
    X = np.array([[1.0], [1.0], [0.0]])
    y = np.array([2.0, 2.0, 1.0])
    model = BayesianRidge(
        max_iter=1,
        alpha_init=2.0,
        lambda_init=4.0,
        lambda_1=1.0,
        lambda_2=2.0,
        alpha_1=3.0,
        alpha_2=4.0,
        fit_intercept=False,
    ).fit(X, y)
    alpha, lambda_ = 17 / 22, 0.5
    assert model.n_iter_ == 1
    assert_allclose(model.lambda_, lambda_)
    assert_allclose(model.alpha_, alpha)
    # coef_ and sigma_ are refreshed with the final alpha_ and lambda_
    assert_allclose(model.coef_, [4 * alpha / (lambda_ + 2 * alpha)])
    assert_allclose(model.sigma_, [[1 / (lambda_ + 2 * alpha)]])


def test_default_initial_values():
    X, y = make_data()
    default = BayesianRidge(max_iter=1).fit(X, y)
    explicit = BayesianRidge(
        max_iter=1, alpha_init=1 / np.var(y), lambda_init=1.0
    ).fit(X, y)
    assert_allclose(default.alpha_, explicit.alpha_)
    assert_allclose(default.lambda_, explicit.lambda_)


@pytest.mark.parametrize("shape", [(40, 4), (12, 20)])
@pytest.mark.parametrize(
    "hyper",
    [(0.0, 0.0, 0.0, 0.0), (2.0, 0.5, 3.0, 1.5)],
    ids=["flat", "informative"],
)
def test_converges_to_stationary_point_of_evidence(shape, hyper):
    X, y = make_data(*shape, noise=1.0)
    a1, a2, l1, l2 = hyper
    model = BayesianRidge(
        alpha_1=a1,
        alpha_2=a2,
        lambda_1=l1,
        lambda_2=l2,
        fit_intercept=False,
        **TIGHT,
    ).fit(X, y)
    assert model.n_iter_ < TIGHT["max_iter"]

    def objective(log_params):
        return log_evidence(X, y, *np.exp(log_params), *hyper)

    at = np.log([model.alpha_, model.lambda_])
    h = 1e-3
    for step in h * np.eye(2):
        up, here, down = objective(at + step), objective(at), objective(at - step)
        assert abs(up - down) / (2 * h) < 1e-4  # zero gradient
        assert up < here > down  # and a maximum


def test_result_does_not_depend_on_initialisation():
    X, y = make_data()
    fits = [
        BayesianRidge(alpha_init=a, lambda_init=l, **TIGHT).fit(X, y)
        for a, l in [(None, None), (1e-2, 1e2), (1e2, 1e-2)]
    ]
    for other in fits[1:]:
        assert_allclose(other.coef_, fits[0].coef_, rtol=1e-6)
        assert_allclose(other.alpha_, fits[0].alpha_, rtol=1e-6)
        assert_allclose(other.lambda_, fits[0].lambda_, rtol=1e-6)


def test_recovers_generating_parameters():
    rng = np.random.RandomState(0)
    n_samples, n_features, alpha, lambda_ = 1000, 50, 4.0, 0.25
    w = rng.normal(scale=lambda_**-0.5, size=n_features)
    X = rng.normal(size=(n_samples, n_features))
    y = X @ w - 7.0 + rng.normal(scale=alpha**-0.5, size=n_samples)
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_, w, atol=0.08)
    assert_allclose(model.intercept_, -7.0, atol=0.08)
    assert_allclose(model.alpha_, alpha, rtol=0.15)  # sampling sd: 5%
    assert_allclose(model.lambda_, lambda_, rtol=0.6)  # sampling sd: 20%


# --------------------------------------------------------------------------
# Scores and convergence
# --------------------------------------------------------------------------


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_scores_are_log_evidence(shape, fit_intercept):
    X, y = make_data(*shape)
    hyper = dict(alpha_1=0.3, alpha_2=0.2, lambda_1=0.4, lambda_2=0.1)
    model = BayesianRidge(
        compute_score=True,
        alpha_init=0.7,
        lambda_init=1.3,
        fit_intercept=fit_intercept,
        **TIGHT,
        **hyper,
    ).fit(X, y)
    if fit_intercept:
        X, y = X - X.mean(axis=0), y - y.mean()
    assert isinstance(model.scores_, np.ndarray)
    assert model.scores_.shape == (model.n_iter_ + 1,)
    first = log_evidence(X, y, 0.7, 1.3, *hyper.values())
    last = log_evidence(X, y, model.alpha_, model.lambda_, *hyper.values())
    assert_allclose(model.scores_[[0, -1]], [first, last], rtol=1e-6)
    assert last > first


@pytest.mark.xfail(
    strict=True,
    reason="the last score is computed with coef_ of the previous iteration but "
    "the refreshed residuals, so it is off unless the fit has fully converged",
)
def test_last_score_matches_returned_parameters():
    X, y = make_data()
    model = BayesianRidge(
        max_iter=1, compute_score=True, fit_intercept=False, **FLAT
    ).fit(X, y)
    expected = log_evidence(X, y, model.alpha_, model.lambda_)
    assert_allclose(model.scores_[-1], expected, rtol=1e-6)


def test_compute_score_does_not_change_fit():
    X, y = make_data()
    without = BayesianRidge(compute_score=False).fit(X, y)
    with_score = BayesianRidge(compute_score=True).fit(X, y)
    assert len(without.scores_) == 0
    assert_array_equal(without.coef_, with_score.coef_)
    assert_array_equal(without.sigma_, with_score.sigma_)
    assert without.n_iter_ == with_score.n_iter_


def test_max_iter_and_tol_control_stopping():
    X, y = make_data()
    assert BayesianRidge(max_iter=3, tol=1e-300).fit(X, y).n_iter_ == 3
    # convergence needs two successive coef_, so it cannot stop before 2
    assert BayesianRidge(tol=1e10).fit(X, y).n_iter_ == 2
    loose = BayesianRidge(tol=1e-2).fit(X, y).n_iter_
    tight = BayesianRidge(tol=1e-10).fit(X, y).n_iter_
    assert loose < tight < 300


def test_verbose_reports_convergence(capsys):
    X, y = make_data()
    BayesianRidge(verbose=False).fit(X, y)
    assert capsys.readouterr().out == ""
    BayesianRidge(verbose=True).fit(X, y)
    assert "Convergence" in capsys.readouterr().out


# --------------------------------------------------------------------------
# Invariances
# --------------------------------------------------------------------------


def test_scaling_y():
    X, y = make_data()
    base = BayesianRidge(**FLAT, **TIGHT).fit(X, y)
    scaled = BayesianRidge(**FLAT, **TIGHT).fit(X, 10 * y)
    assert_allclose(scaled.coef_, 10 * base.coef_, rtol=1e-6)
    assert_allclose(scaled.intercept_, 10 * base.intercept_, rtol=1e-6)
    assert_allclose(scaled.alpha_, base.alpha_ / 100, rtol=1e-6)
    assert_allclose(scaled.lambda_, base.lambda_ / 100, rtol=1e-6)


def test_translation_only_changes_intercept():
    X, y = make_data()
    base = BayesianRidge().fit(X, y)
    shift = np.array([10.0, -5.0, 3.0, 0.0])
    moved = BayesianRidge().fit(X + shift, y + 7)
    assert_allclose(moved.coef_, base.coef_)
    assert_allclose(moved.sigma_, base.sigma_)
    assert_allclose(moved.intercept_, base.intercept_ + 7 - shift @ base.coef_)


# --------------------------------------------------------------------------
# Predict
# --------------------------------------------------------------------------


def test_predict_mean():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    X_new = make_data(seed=1)[0]
    expected = X_new @ model.coef_ + model.intercept_
    assert_allclose(model.predict(X_new), expected)
    assert_allclose(model.predict(sp.csr_matrix(X_new)), expected)
    mean, std = model.predict(X_new, return_std=True)
    assert_allclose(mean, expected)
    assert std.shape == (len(X_new),)


def test_predict_std_without_intercept():
    X, y = make_data()
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    X_new = make_data(n_samples=5, seed=1)[0]
    _, cov = posterior(X, y, model.alpha_, model.lambda_)
    expected = [np.sqrt(1 / model.alpha_ + x @ cov @ x) for x in X_new]
    _, std = model.predict(X_new, return_std=True)
    assert_allclose(std, expected)
    # only the noise is left at the origin, and uncertainty grows away from it
    _, std = model.predict([[0] * 4, [1] * 4, [10] * 4], return_std=True)
    assert_allclose(std[0], model.alpha_**-0.5)
    assert std[0] < std[1] < std[2]


@pytest.mark.xfail(
    strict=True,
    reason="sigma_ describes centred features but predict(return_std=True) does "
    "not subtract X_offset_, so the std depends on the origin of X",
)
def test_predict_std_is_translation_invariant_with_intercept():
    X, y = make_data()
    _, std = BayesianRidge().fit(X, y).predict(X, return_std=True)
    _, moved = BayesianRidge().fit(X + 100, y).predict(X + 100, return_std=True)
    assert_allclose(moved, std, rtol=1e-6)


@pytest.mark.xfail(
    strict=True,
    raises=(TypeError, ValueError),  # depends on the shape of X
    reason="predict documents sparse X, but return_std=True uses np.dot on it",
)
def test_predict_std_sparse():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    _, expected = model.predict(X, return_std=True)
    _, std = model.predict(sp.csr_matrix(X), return_std=True)
    assert_allclose(std, expected)


# --------------------------------------------------------------------------
# Sample weights
# --------------------------------------------------------------------------


def test_unit_weights_match_no_weights():
    X, y = make_data()
    base = BayesianRidge().fit(X, y)
    weighted = BayesianRidge().fit(X, y, sample_weight=np.ones(len(y)))
    assert_allclose(weighted.coef_, base.coef_)
    assert_allclose(weighted.intercept_, base.intercept_)
    assert_allclose(weighted.alpha_, base.alpha_)
    assert_allclose(weighted.sigma_, base.sigma_)


def test_weighted_posterior():
    X, y = make_data()
    w = np.random.RandomState(1).uniform(0.1, 3, size=len(y))
    model = BayesianRidge().fit(X, y, sample_weight=w)
    X_mean, y_mean = np.average(X, axis=0, weights=w), np.average(y, weights=w)
    root = np.sqrt(w)
    mean, cov = posterior(
        (X - X_mean) * root[:, None], (y - y_mean) * root, model.alpha_, model.lambda_
    )
    assert_allclose(model.X_offset_, X_mean)
    assert_allclose(model.coef_, mean)
    assert_allclose(model.sigma_, cov)
    assert_allclose(model.intercept_, y_mean - X_mean @ mean)


def test_weights_scale_noise_precision():
    # The noise variance of sample i is 1 / (alpha_ * w_i)
    X, y = make_data()
    w = np.random.RandomState(1).uniform(0.1, 3, size=len(y))
    base = BayesianRidge(**FLAT, **TIGHT).fit(X, y, sample_weight=w)
    scaled = BayesianRidge(**FLAT, **TIGHT).fit(X, y, sample_weight=5 * w)
    assert_allclose(scaled.coef_, base.coef_, rtol=1e-6)
    assert_allclose(scaled.lambda_, base.lambda_, rtol=1e-6)
    assert_allclose(scaled.alpha_, base.alpha_ / 5, rtol=1e-6)


@pytest.mark.xfail(
    strict=True,
    reason="known scikit-learn issue: the alpha_ update counts rows, not weights",
)
@pytest.mark.parametrize("weights", [[0, 1], [1, 2]], ids=["removal", "repetition"])
def test_integer_weights_equal_repeating_samples(weights):
    X, y = make_data()
    w = np.resize(weights, len(y))
    weighted = BayesianRidge(**TIGHT).fit(X, y, sample_weight=w)
    repeated = BayesianRidge(**TIGHT).fit(np.repeat(X, w, axis=0), np.repeat(y, w))
    assert_allclose(weighted.coef_, repeated.coef_, rtol=1e-6)
    assert_allclose(weighted.alpha_, repeated.alpha_, rtol=1e-6)


# --------------------------------------------------------------------------
# Degenerate data
# --------------------------------------------------------------------------


def test_constant_target():
    X, _ = make_data()
    model = BayesianRidge(compute_score=True).fit(X, np.full(len(X), 3.0))
    mean, std = model.predict(X, return_std=True)
    assert_allclose(model.coef_, 0, atol=1e-10)
    assert_allclose(mean, 3.0)
    assert np.all(std < 0.01)
    assert np.all(np.isfinite(model.scores_))


def test_constant_feature_gets_zero_weight():
    X, y = make_data()
    X[:, 1] = 5.0
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_[1], 0, atol=1e-10)
    # nothing is learnt about it: its posterior variance is the prior variance
    assert_allclose(model.sigma_[1, 1], 1 / model.lambda_)


def test_single_sample():
    model = BayesianRidge().fit([[1.0, 2.0]], [3.0])
    assert_allclose(model.coef_, 0)
    assert_allclose(model.predict([[5.0, -1.0]]), 3.0)


# --------------------------------------------------------------------------
# Estimator API and validation
# --------------------------------------------------------------------------


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_dtype_is_preserved(dtype):
    X, y = make_data()
    model = BayesianRidge().fit(X.astype(dtype), y.astype(dtype))
    assert model.coef_.dtype == model.sigma_.dtype == dtype
    assert model.predict(X.astype(dtype)).dtype == dtype
    assert_allclose(model.coef_, BayesianRidge().fit(X, y).coef_, rtol=1e-3)


def test_copy_X():
    X, y = make_data()
    original = X.copy()
    copied = BayesianRidge(copy_X=True).fit(X, y, sample_weight=np.full(len(y), 2.0))
    assert_array_equal(X, original)
    inplace = BayesianRidge(copy_X=False).fit(X, y, sample_weight=np.full(len(y), 2.0))
    assert_allclose(inplace.coef_, copied.coef_)


def test_fit_leaves_parameters_alone_and_refit_resets_state():
    X, y = make_data()
    model = BayesianRidge(compute_score=True)
    params = model.get_params()
    assert model.fit(X, y) is model
    assert model.get_params() == params
    model.fit(X[:, :2], y)
    fresh = clone(model).fit(X[:, :2], y)
    assert model.n_features_in_ == 2
    assert_array_equal(model.coef_, fresh.coef_)
    assert_array_equal(model.scores_, fresh.scores_)


@pytest.mark.parametrize(
    "params",
    [
        {"max_iter": 0},
        {"max_iter": 1.5},
        {"tol": 0},
        {"alpha_1": -1},
        {"alpha_2": -1},
        {"lambda_1": -1},
        {"lambda_2": -1},
        {"alpha_init": -1},
        {"lambda_init": -1},
        {"compute_score": "yes"},
        {"fit_intercept": "yes"},
        {"copy_X": "yes"},
    ],
    ids=str,
)
def test_invalid_parameters(params):
    X, y = make_data()
    with pytest.raises(ValueError, match=f"The '{next(iter(params))}' parameter"):
        BayesianRidge(**params).fit(X, y)


def test_invalid_inputs():
    X, y = make_data()
    X_nan = X.copy()
    X_nan[0, 0] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        BayesianRidge().fit(X_nan, y)
    with pytest.raises(ValueError, match="inconsistent numbers of samples"):
        BayesianRidge().fit(X, y[:-1])
    with pytest.raises(ValueError, match="1d array"):
        BayesianRidge().fit(X, np.column_stack([y, y]))
    with pytest.raises(ValueError, match="sample_weight"):
        BayesianRidge().fit(X, y, sample_weight=np.ones(len(y) - 1))
    with pytest.raises(TypeError, match="[Ss]parse"):
        BayesianRidge().fit(sp.csr_matrix(X), y)


def test_column_vector_y_warns():
    X, y = make_data()
    with pytest.warns(DataConversionWarning):
        model = BayesianRidge().fit(X, y[:, None])
    assert_array_equal(model.coef_, BayesianRidge().fit(X, y).coef_)


def test_predict_errors():
    X, y = make_data()
    with pytest.raises(NotFittedError):
        BayesianRidge().predict(X)
    with pytest.raises(ValueError, match="expecting 4 features"):
        BayesianRidge().fit(X, y).predict(X[:, :3])
