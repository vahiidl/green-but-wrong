"""Tests for sklearn.linear_model.BayesianRidge.

Expected values come from independent references (closed-form Gaussian
posterior, multivariate normal evidence, Ridge), not from recorded output.

Tests marked ``xfail(strict=True)`` assert the correct behaviour for defects
present in scikit-learn 1.6.1. They start failing as XPASS once a defect is
fixed, at which point the marker should be removed.
"""

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from scipy import sparse
from scipy.stats import multivariate_normal

from sklearn.base import clone
from sklearn.exceptions import NotFittedError
from sklearn.linear_model import BayesianRidge, Ridge

NO_HYPERPRIOR = dict(alpha_1=0.0, alpha_2=0.0, lambda_1=0.0, lambda_2=0.0)
INFORMATIVE = dict(alpha_1=1.5, alpha_2=0.7, lambda_1=2.5, lambda_2=0.3)

TALL, SQUARE, WIDE = (30, 4), (6, 6), (5, 9)
SHAPES = [TALL, SQUARE, WIDE]


def make_data(shape, seed=0, noise=0.5, intercept=3.0):
    rng = np.random.RandomState(seed)
    n_samples, n_features = shape
    X = rng.normal(size=shape) + 1.0
    coef = np.arange(1, n_features + 1, dtype=float)
    y = X @ coef + intercept + noise * rng.normal(size=n_samples)
    return X, y


@pytest.fixture
def data():
    return make_data(TALL)


def posterior(X, y, alpha, lambda_):
    """Mean and covariance of w for y ~ N(Xw, I/alpha), w ~ N(0, I/lambda)."""
    cov = np.linalg.inv(lambda_ * np.eye(X.shape[1]) + alpha * X.T @ X)
    return alpha * cov @ X.T @ y, cov


def log_evidence(X, y, alpha, lambda_, alpha_1, alpha_2, lambda_1, lambda_2):
    """log p(y | alpha, lambda) plus the unnormalised log Gamma hyperpriors."""
    cov = np.eye(len(y)) / alpha + X @ X.T / lambda_
    return (
        multivariate_normal(np.zeros(len(y)), cov).logpdf(y)
        + alpha_1 * np.log(alpha)
        - alpha_2 * alpha
        + lambda_1 * np.log(lambda_)
        - lambda_2 * lambda_
    )


# --------------------------------------------------------------------------
# Posterior and hyper-parameter updates
# --------------------------------------------------------------------------


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_coef_is_posterior_mean(shape, fit_intercept):
    X, y = make_data(shape)
    model = BayesianRidge(fit_intercept=fit_intercept, **INFORMATIVE).fit(X, y)
    Xc, yc = (X - X.mean(0), y - y.mean()) if fit_intercept else (X, y)
    mean, _ = posterior(Xc, yc, model.alpha_, model.lambda_)
    assert_allclose(model.coef_, mean, rtol=1e-8)


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("weighted", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_matches_ridge_with_same_penalty(shape, weighted, fit_intercept):
    X, y = make_data(shape)
    w = np.random.RandomState(1).uniform(0.2, 3, len(y)) if weighted else None
    model = BayesianRidge(fit_intercept=fit_intercept, **INFORMATIVE)
    model.fit(X, y, sample_weight=w)
    ridge = Ridge(
        alpha=model.lambda_ / model.alpha_,
        fit_intercept=fit_intercept,
        solver="svd",
    ).fit(X, y, sample_weight=w)
    assert_allclose(model.coef_, ridge.coef_, rtol=1e-8)
    assert_allclose(model.intercept_, ridge.intercept_, rtol=1e-8)


@pytest.mark.parametrize(
    "shape",
    [
        TALL,
        SQUARE,
        pytest.param(
            WIDE,
            marks=pytest.mark.xfail(
                strict=True,
                reason="sigma_ uses the thin SVD, so it drops the 1/lambda_ prior "
                "variance in the null space of X when n_features > n_samples",
            ),
        ),
    ],
)
def test_sigma_is_posterior_covariance(shape):
    X, y = make_data(shape)
    model = BayesianRidge(fit_intercept=False, **INFORMATIVE).fit(X, y)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)
    assert_allclose(model.sigma_, cov, rtol=1e-7, atol=1e-10)


@pytest.mark.parametrize("shape", SHAPES)
def test_single_mackay_update(shape):
    """One iteration from known initial values, including all hyperpriors."""
    X, y = make_data(shape)
    alpha0, lambda0 = 0.8, 2.0
    model = BayesianRidge(
        max_iter=1,
        alpha_init=alpha0,
        lambda_init=lambda0,
        fit_intercept=False,
        **INFORMATIVE,
    ).fit(X, y)

    mean, cov = posterior(X, y, alpha0, lambda0)
    gamma = X.shape[1] - lambda0 * np.trace(cov)
    rss = np.sum((y - X @ mean) ** 2)
    h = INFORMATIVE
    expected_lambda = (gamma + 2 * h["lambda_1"]) / (mean @ mean + 2 * h["lambda_2"])
    expected_alpha = (len(y) - gamma + 2 * h["alpha_1"]) / (rss + 2 * h["alpha_2"])

    assert model.n_iter_ == 1
    assert_allclose(model.lambda_, expected_lambda, rtol=1e-8)
    assert_allclose(model.alpha_, expected_alpha, rtol=1e-8)


def test_default_initial_values(data):
    X, y = data
    default = BayesianRidge(max_iter=1).fit(X, y)
    explicit = BayesianRidge(
        max_iter=1, alpha_init=1 / np.var(y), lambda_init=1.0
    ).fit(X, y)
    assert_allclose(default.alpha_, explicit.alpha_, rtol=1e-10)
    assert_allclose(default.lambda_, explicit.lambda_, rtol=1e-10)


def test_converged_solution_maximises_evidence(data):
    X, y = data
    model = BayesianRidge(tol=1e-12, fit_intercept=False, **INFORMATIVE).fit(X, y)
    a, l = model.alpha_, model.lambda_
    best = log_evidence(X, y, a, l, **INFORMATIVE)
    for factor in (0.9, 0.99, 1.01, 1.1):
        assert log_evidence(X, y, a * factor, l, **INFORMATIVE) < best
        assert log_evidence(X, y, a, l * factor, **INFORMATIVE) < best


def test_converged_solution_independent_of_init(data):
    X, y = data
    a = BayesianRidge(tol=1e-10, alpha_init=0.01, lambda_init=10.0).fit(X, y)
    b = BayesianRidge(tol=1e-10, alpha_init=50.0, lambda_init=1e-3).fit(X, y)
    assert_allclose(a.coef_, b.coef_, rtol=1e-6)
    assert_allclose(a.alpha_, b.alpha_, rtol=1e-6)
    assert_allclose(a.lambda_, b.lambda_, rtol=1e-6)


def test_recovers_generating_parameters():
    rng = np.random.RandomState(0)
    coef = rng.normal(scale=2.0, size=50)
    X = rng.normal(size=(5000, 50))
    y = X @ coef - 4.0 + rng.normal(scale=0.5, size=5000)
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_, coef, atol=0.04)
    assert_allclose(model.intercept_, -4.0, atol=0.04)
    assert_allclose(model.alpha_, 1 / 0.5**2, rtol=0.1)
    assert_allclose(model.lambda_, 1 / np.mean(coef**2), rtol=0.05)


# --------------------------------------------------------------------------
# Convergence control
# --------------------------------------------------------------------------


def test_max_iter_and_tol(data):
    X, y = data
    assert BayesianRidge(max_iter=3, tol=1e-300).fit(X, y).n_iter_ == 3
    loose = BayesianRidge(tol=1e-1).fit(X, y).n_iter_
    tight = BayesianRidge(tol=1e-10).fit(X, y).n_iter_
    assert loose < tight < 300
    # Convergence compares successive iterates, so it needs at least two.
    assert BayesianRidge(tol=1e10).fit(X, y).n_iter_ == 2


def test_verbose_reports_convergence(data, capsys):
    BayesianRidge().fit(*data)
    assert capsys.readouterr().out == ""
    BayesianRidge(verbose=True).fit(*data)
    assert "Convergence after" in capsys.readouterr().out


# --------------------------------------------------------------------------
# scores_
# --------------------------------------------------------------------------


@pytest.mark.parametrize("hyper", [NO_HYPERPRIOR, INFORMATIVE])
@pytest.mark.parametrize("shape", SHAPES)
def test_initial_score_is_log_evidence(shape, hyper):
    X, y = make_data(shape)
    model = BayesianRidge(
        compute_score=True,
        fit_intercept=False,
        alpha_init=0.8,
        lambda_init=2.0,
        **hyper,
    ).fit(X, y)
    assert_allclose(model.scores_[0], log_evidence(X, y, 0.8, 2.0, **hyper), rtol=1e-9)


@pytest.mark.xfail(
    strict=True,
    reason="the last score mixes the final alpha_, lambda_ and residuals with the "
    "coefficients of the previous iteration",
)
@pytest.mark.parametrize("shape", SHAPES)
def test_final_score_is_log_evidence(shape):
    X, y = make_data(shape)
    model = BayesianRidge(
        compute_score=True, fit_intercept=False, max_iter=1, **INFORMATIVE
    ).fit(X, y)
    expected = log_evidence(X, y, model.alpha_, model.lambda_, **INFORMATIVE)
    assert_allclose(model.scores_[-1], expected, rtol=1e-9)


def test_final_score_at_convergence(data):
    """Once converged the previous and final coefficients coincide."""
    X, y = data
    model = BayesianRidge(
        compute_score=True, fit_intercept=False, tol=1e-12, **INFORMATIVE
    ).fit(X, y)
    expected = log_evidence(X, y, model.alpha_, model.lambda_, **INFORMATIVE)
    assert_allclose(model.scores_[-1], expected, rtol=1e-9)
    assert model.scores_.shape == (model.n_iter_ + 1,)
    assert model.scores_[-1] > model.scores_[0]


def test_compute_score_does_not_change_fit(data):
    X, y = data
    off = BayesianRidge().fit(X, y)
    on = BayesianRidge(compute_score=True).fit(X, y)
    assert len(off.scores_) == 0
    assert_array_equal(off.coef_, on.coef_)
    assert off.alpha_ == on.alpha_
    assert off.lambda_ == on.lambda_


# --------------------------------------------------------------------------
# Intercept
# --------------------------------------------------------------------------


def test_intercept_attributes(data):
    X, y = data
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.X_offset_, X.mean(axis=0))
    assert_array_equal(model.X_scale_, np.ones(X.shape[1]))
    assert_allclose(model.intercept_, y.mean() - X.mean(axis=0) @ model.coef_)

    model = BayesianRidge(fit_intercept=False).fit(X, y)
    assert model.intercept_ == 0.0
    assert_array_equal(model.X_offset_, np.zeros(X.shape[1]))
    assert_allclose(model.predict(np.zeros((1, X.shape[1]))), 0.0)


def test_translation_only_changes_intercept(data):
    X, y = data
    base = BayesianRidge().fit(X, y)
    moved = BayesianRidge().fit(X + 10.0, y - 7.0)
    assert_allclose(moved.coef_, base.coef_, rtol=1e-8)
    assert_allclose(moved.sigma_, base.sigma_, rtol=1e-8, atol=1e-12)
    assert_allclose(moved.predict(X + 10.0), base.predict(X) - 7.0, rtol=1e-8)


# --------------------------------------------------------------------------
# Prediction
# --------------------------------------------------------------------------


def test_predict_mean_and_std(data):
    X, y = data
    X_new = np.random.RandomState(3).normal(size=(7, X.shape[1]))
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    mean, std = model.predict(X_new, return_std=True)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)
    assert_allclose(mean, X_new @ model.coef_)
    assert_array_equal(mean, model.predict(X_new))
    assert_allclose(std, [np.sqrt(x @ cov @ x + 1 / model.alpha_) for x in X_new])


@pytest.mark.xfail(
    strict=True,
    reason="predict(return_std=True) does not subtract X_offset_, although sigma_ is "
    "the posterior covariance for centred features",
)
def test_std_invariant_to_feature_translation(data):
    X, y = data
    _, std = BayesianRidge().fit(X, y).predict(X, return_std=True)
    _, moved = BayesianRidge().fit(X + 100, y).predict(X + 100, return_std=True)
    assert_allclose(moved, std, rtol=1e-6)


def test_predict_sparse_matches_dense(data):
    X, y = data
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.predict(sparse.csr_matrix(X)), model.predict(X))


def test_predict_errors(data):
    X, y = data
    with pytest.raises(NotFittedError):
        BayesianRidge().predict(X)
    with pytest.raises(ValueError, match="features"):
        BayesianRidge().fit(X, y).predict(X[:, :-1])


# --------------------------------------------------------------------------
# Sample weights
# --------------------------------------------------------------------------


def test_unit_weights_equal_no_weights(data):
    X, y = data
    plain = BayesianRidge().fit(X, y)
    for w in (np.ones(len(y)), 1.0):
        weighted = BayesianRidge().fit(X, y, sample_weight=w)
        assert_allclose(weighted.coef_, plain.coef_, rtol=1e-10)
        assert_allclose(weighted.alpha_, plain.alpha_, rtol=1e-10)
        assert_allclose(weighted.sigma_, plain.sigma_, rtol=1e-8, atol=1e-14)


def test_weighted_posterior(data):
    """Weights scale the noise precision of each sample: alpha_i = alpha * w_i."""
    X, y = data
    w = np.random.RandomState(1).uniform(0.2, 3, len(y))
    model = BayesianRidge().fit(X, y, sample_weight=w)
    x_mean, y_mean = np.average(X, axis=0, weights=w), np.average(y, weights=w)
    Xc = X - x_mean
    precision = model.lambda_ * np.eye(X.shape[1]) + model.alpha_ * (Xc.T * w) @ Xc
    cov = np.linalg.inv(precision)
    assert_allclose(model.X_offset_, x_mean)
    assert_allclose(model.sigma_, cov, rtol=1e-7, atol=1e-12)
    assert_allclose(model.coef_, model.alpha_ * cov @ (Xc.T * w) @ (y - y_mean))
    assert_allclose(model.intercept_, y_mean - x_mean @ model.coef_)


@pytest.mark.xfail(
    strict=True,
    reason="n_samples, not the sum of weights, enters the alpha_ update; scikit-learn "
    "lists this as a known failure of its weight equivalence checks (#16298)",
)
@pytest.mark.parametrize("low", [0, 1], ids=["removal", "repetition"])
def test_integer_weights_equal_repetition(data, low):
    X, y = data
    w = np.arange(len(y)) % 3 + low if low else np.arange(len(y)) % 2
    init = dict(alpha_init=1.0, lambda_init=1.0, tol=1e-10)
    weighted = BayesianRidge(**init).fit(X, y, sample_weight=w)
    repeated = BayesianRidge(**init).fit(np.repeat(X, w, axis=0), np.repeat(y, w))
    assert_allclose(weighted.alpha_, repeated.alpha_, rtol=1e-6)
    assert_allclose(weighted.coef_, repeated.coef_, rtol=1e-6)


# --------------------------------------------------------------------------
# Input handling
# --------------------------------------------------------------------------


def test_float32_is_preserved(data):
    X, y = data
    m64 = BayesianRidge().fit(X, y)
    m32 = BayesianRidge().fit(X.astype(np.float32), y.astype(np.float32))
    for name in ("coef_", "sigma_", "alpha_", "lambda_"):
        assert getattr(m32, name).dtype == np.float32, name
        assert getattr(m64, name).dtype == np.float64, name
    assert m32.predict(X.astype(np.float32)).dtype == np.float32
    assert_allclose(m32.coef_, m64.coef_, rtol=1e-3)


@pytest.mark.parametrize("weighted", [True, False])
def test_fit_does_not_modify_inputs_or_params(data, weighted):
    X, y = data
    w = np.linspace(0.5, 2, len(y)) if weighted else None
    X0, y0 = X.copy(), y.copy()
    model = BayesianRidge(alpha_init=0.5, compute_score=True)
    params = model.get_params()
    assert model.fit(X, y, sample_weight=w) is model
    assert_array_equal(X, X0)
    assert_array_equal(y, y0)
    assert model.get_params() == params


def test_copy_X_false_gives_same_fit(data):
    X, y = data
    expected = BayesianRidge().fit(X, y)
    model = BayesianRidge(copy_X=False).fit(X.copy(), y)
    assert_allclose(model.coef_, expected.coef_)
    assert_allclose(model.intercept_, expected.intercept_)


def test_refit_and_clone_are_independent_of_previous_fit(data):
    X, y = data
    model = BayesianRidge(compute_score=True).fit(*make_data(WIDE))
    fresh = clone(model)
    assert not hasattr(fresh, "coef_")
    model.fit(X, y)
    fresh.fit(X, y)
    assert_array_equal(model.coef_, fresh.coef_)
    assert_array_equal(model.scores_, fresh.scores_)
    assert model.n_features_in_ == X.shape[1]


def test_dataframe_feature_names(data):
    pd = pytest.importorskip("pandas")
    X, y = data
    df = pd.DataFrame(X, columns=list("abcd"))
    model = BayesianRidge().fit(df, y)
    assert list(model.feature_names_in_) == list("abcd")
    expected = BayesianRidge().fit(X, y).predict(X, return_std=True)
    for actual, exp in zip(model.predict(df, return_std=True), expected):
        assert_allclose(actual, exp)


def test_fit_rejects_bad_data(data):
    X, y = data
    X_nan = X.copy()
    X_nan[0, 0] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        BayesianRidge().fit(X_nan, y)
    with pytest.raises(ValueError, match="inconsistent numbers of samples"):
        BayesianRidge().fit(X, y[:-1])
    with pytest.raises(ValueError, match="1d array"):
        BayesianRidge().fit(X, np.c_[y, y])
    with pytest.raises(TypeError, match="[Ss]parse"):
        BayesianRidge().fit(sparse.csr_matrix(X), y)
    with pytest.raises(ValueError, match="sample_weight"):
        BayesianRidge().fit(X, y, sample_weight=np.ones(len(y) - 1))


@pytest.mark.parametrize(
    "name, value",
    [
        ("max_iter", 0),
        ("max_iter", 1.5),
        ("tol", 0),
        ("alpha_1", -1),
        ("alpha_2", -1),
        ("lambda_1", -1),
        ("lambda_2", -1),
        ("alpha_init", -1),
        ("lambda_init", -1),
        ("compute_score", "yes"),
        ("fit_intercept", "yes"),
        ("copy_X", "yes"),
    ],
)
def test_invalid_parameters(data, name, value):
    with pytest.raises(ValueError, match=f"'{name}' parameter"):
        BayesianRidge(**{name: value}).fit(*data)


# --------------------------------------------------------------------------
# Degenerate problems
# --------------------------------------------------------------------------


@pytest.mark.parametrize("shape", SHAPES)
def test_constant_target(shape):
    X, _ = make_data(shape)
    model = BayesianRidge(compute_score=True).fit(X, np.full(len(X), 2.5))
    mean, std = model.predict(X, return_std=True)
    assert_allclose(model.coef_, 0, atol=1e-10)
    assert_allclose(mean, 2.5)
    assert np.all(std < 0.01)
    assert np.all(np.isfinite(model.scores_))


def test_constant_feature_gets_zero_coef(data):
    X, y = data
    model = BayesianRidge().fit(np.c_[X, np.full(len(y), 5.0)], y)
    assert_allclose(model.coef_[-1], 0, atol=1e-10)
    assert_allclose(model.coef_[:-1], BayesianRidge().fit(X, y).coef_, rtol=1e-2)


def test_duplicated_features_share_weight(data):
    X, y = data
    model = BayesianRidge().fit(np.c_[X, X[:, 0]], y)
    assert_allclose(model.coef_[0], model.coef_[-1], rtol=1e-6)


def test_single_sample():
    model = BayesianRidge().fit([[1.0, 2.0]], [3.0])
    assert_allclose(model.coef_, 0, atol=1e-12)
    assert_allclose(model.predict([[5.0, -1.0]]), 3.0)


@pytest.mark.xfail(
    strict=True,
    raises=ValueError,
    reason="lambda_init=0 passes parameter validation, but the score takes log(0) "
    "and raises 'math domain error'",
)
def test_zero_lambda_init_with_score(data):
    model = BayesianRidge(lambda_init=0, compute_score=True).fit(*data)
    assert np.isfinite(model.scores_[-1])
