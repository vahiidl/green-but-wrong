"""Tests for sklearn.linear_model.BayesianRidge.

Numerical results are checked against a deliberately naive reference
(`reference_fit`) that uses explicit inverses and the n x n marginal covariance
rather than the SVD shortcuts of the implementation.

Tests marked `xfail(strict=True)` assert the mathematically / documented correct
behaviour where the installed version (1.6.1) deviates from it. They start
failing the suite, on purpose, once the defect is fixed.
"""

import numpy as np
import pytest
import scipy.sparse as sp
from numpy.testing import assert_allclose, assert_array_equal

from sklearn.linear_model import BayesianRidge, Ridge
from sklearn.utils._param_validation import InvalidParameterError

# Distinct, non-negligible values, so that swapping or dropping any one shows.
HYPER = dict(alpha_1=0.3, alpha_2=0.7, lambda_1=1.1, lambda_2=0.4)
SHAPES = [(40, 4), (6, 6), (5, 9)]  # n > p, n == p, n < p


def make_data(n_samples=40, n_features=4, noise=0.5, seed=0):
    rng = np.random.RandomState(seed)
    X = rng.normal(size=(n_samples, n_features))
    w = rng.normal(size=n_features)
    y = X @ w + noise * rng.normal(size=n_samples)
    return X, y


def posterior(X, y, alpha, lambda_):
    """Mean and covariance of w | y for y ~ N(Xw, 1/alpha), w ~ N(0, 1/lambda)."""
    cov = np.linalg.inv(lambda_ * np.eye(X.shape[1]) + alpha * X.T @ X)
    return alpha * cov @ X.T @ y, cov


def log_evidence(X, y, alpha, lambda_, alpha_1, alpha_2, lambda_1, lambda_2):
    """log N(y | 0, I/alpha + XX'/lambda) plus the (unnormalised) Gamma priors."""
    n = len(y)
    M = np.eye(n) / alpha + X @ X.T / lambda_
    _, logdet = np.linalg.slogdet(M)
    value = -0.5 * (logdet + y @ np.linalg.solve(M, y) + n * np.log(2 * np.pi))
    value += alpha_1 * np.log(alpha) - alpha_2 * alpha
    value += lambda_1 * np.log(lambda_) - lambda_2 * lambda_
    return value


def reference_fit(X, y, n_iter, alpha_1, alpha_2, lambda_1, lambda_2):
    """MacKay updates; returns the visited (alpha, lambda), initial one included."""
    n, p = X.shape
    alpha, lambda_ = 1 / np.var(y), 1.0
    path = [(alpha, lambda_)]
    for _ in range(n_iter):
        mean, cov = posterior(X, y, alpha, lambda_)
        gamma = p - lambda_ * np.trace(cov)
        rss = np.sum((y - X @ mean) ** 2)
        lambda_ = (gamma + 2 * lambda_1) / (mean @ mean + 2 * lambda_2)
        alpha = (n - gamma + 2 * alpha_1) / (rss + 2 * alpha_2)
        path.append((alpha, lambda_))
    return path


# --------------------------------------------------------------------------
# Optimisation of alpha / lambda, posterior mean and covariance
# --------------------------------------------------------------------------


@pytest.mark.parametrize("n_iter", [1, 2, 5])
@pytest.mark.parametrize("shape", SHAPES)
def test_fit_matches_reference(shape, n_iter):
    X, y = make_data(*shape)
    model = BayesianRidge(
        max_iter=n_iter, tol=1e-300, fit_intercept=False, compute_score=True, **HYPER
    ).fit(X, y)
    path = reference_fit(X, y, n_iter, **HYPER)
    alpha, lambda_ = path[-1]

    assert model.n_iter_ == n_iter
    assert_allclose(model.alpha_, alpha)
    assert_allclose(model.lambda_, lambda_)
    # coef_ must belong to the *final* alpha_, lambda_
    assert_allclose(model.coef_, posterior(X, y, alpha, lambda_)[0])
    # Final score: see test_final_score_is_evidence_of_final_parameters
    assert model.scores_.shape == (n_iter + 1,)
    assert_allclose(
        model.scores_[:-1], [log_evidence(X, y, a, l, **HYPER) for a, l in path[:-1]]
    )


@pytest.mark.parametrize("shape", [(40, 4), (6, 6)])
def test_sigma_is_posterior_covariance(shape):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    assert_allclose(
        model.sigma_, posterior(X, y, model.alpha_, model.lambda_)[1], atol=1e-12
    )


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="thin SVD drops the null space of X: prior variance there is lost",
)
def test_sigma_is_posterior_covariance_wide():
    X, y = make_data(5, 9)
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    assert_allclose(
        model.sigma_, posterior(X, y, model.alpha_, model.lambda_)[1], atol=1e-8
    )


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="last score mixes the previous iteration's coef with the final rmse",
)
@pytest.mark.parametrize("shape", SHAPES)
def test_final_score_is_evidence_of_final_parameters(shape):
    X, y = make_data(*shape)
    model = BayesianRidge(
        max_iter=1, fit_intercept=False, compute_score=True, **HYPER
    ).fit(X, y)
    assert_allclose(
        model.scores_[-1], log_evidence(X, y, model.alpha_, model.lambda_, **HYPER)
    )


def test_converged_solution_maximises_evidence():
    X, y = make_data()
    flat = dict(alpha_1=0, alpha_2=0, lambda_1=0, lambda_2=0)
    model = BayesianRidge(tol=1e-12, fit_intercept=False, **flat).fit(X, y)
    best = log_evidence(X, y, model.alpha_, model.lambda_, **flat)
    for factor in (0.9, 1.1):
        assert best > log_evidence(X, y, model.alpha_ * factor, model.lambda_, **flat)
        assert best > log_evidence(X, y, model.alpha_, model.lambda_ * factor, **flat)


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("weighted", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_equivalent_to_ridge(shape, weighted, fit_intercept):
    X, y = make_data(*shape)
    X, y = X + 3, y - 7
    sw = np.random.RandomState(1).uniform(0.2, 3, len(y)) if weighted else None
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y, sample_weight=sw)
    ridge = Ridge(
        alpha=model.lambda_ / model.alpha_, fit_intercept=fit_intercept
    ).fit(X, y, sample_weight=sw)
    assert_allclose(model.coef_, ridge.coef_, rtol=1e-6)
    assert_allclose(model.intercept_, ridge.intercept_, rtol=1e-6)


def test_recovers_generating_parameters():
    rng = np.random.RandomState(0)
    X = rng.normal(size=(5000, 3))
    w = np.array([1.0, -2.0, 3.0])
    y = X @ w + 4 + 0.5 * rng.normal(size=5000)
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_, w, atol=0.05)
    assert_allclose(model.intercept_, 4, atol=0.05)
    assert_allclose(model.alpha_, 1 / 0.5**2, rtol=0.1)


# --------------------------------------------------------------------------
# Initial values and stopping
# --------------------------------------------------------------------------


def test_default_initial_values():
    X, y = make_data()
    default = BayesianRidge(max_iter=1).fit(X, y)
    explicit = BayesianRidge(max_iter=1, alpha_init=1 / np.var(y), lambda_init=1.0)
    assert_allclose(default.coef_, explicit.fit(X, y).coef_)


def test_initial_values_are_used():
    X, y = make_data()
    model = BayesianRidge(
        alpha_init=2.5,
        lambda_init=0.2,
        max_iter=1,
        fit_intercept=False,
        compute_score=True,
        **HYPER,
    ).fit(X, y)
    assert_allclose(model.scores_[0], log_evidence(X, y, 2.5, 0.2, **HYPER))


def test_result_independent_of_init_on_well_posed_problem():
    X, y = make_data()
    a = BayesianRidge(tol=1e-12).fit(X, y)
    b = BayesianRidge(tol=1e-12, alpha_init=20.0, lambda_init=30.0).fit(X, y)
    assert_allclose(a.coef_, b.coef_)
    assert_allclose([a.alpha_, a.lambda_], [b.alpha_, b.lambda_])


@pytest.mark.parametrize("factor, expected", [(1.01, 5), (0.99, 6)])
def test_stops_at_first_iteration_meeting_tol(factor, expected):
    X, y = make_data(6, 6)
    path = reference_fit(X, y, 10, **HYPER)
    coefs = np.array([posterior(X, y, a, l)[0] for a, l in path])
    # changes[i] compares iterations i+1 and i+2 (1-based)
    changes = np.abs(np.diff(coefs, axis=0)).sum(axis=1)
    assert np.all(np.diff(changes) < 0)
    # tol just above / below the change observed at the 5th iteration
    tol = factor * changes[3]
    model = BayesianRidge(tol=tol, fit_intercept=False, **HYPER).fit(X, y)
    assert model.n_iter_ == expected


def test_huge_tol_still_needs_two_iterations():
    assert BayesianRidge(tol=1e10).fit(*make_data()).n_iter_ == 2


def test_verbose(capsys):
    X, y = make_data()
    BayesianRidge().fit(X, y)
    assert capsys.readouterr().out == ""
    BayesianRidge(verbose=True).fit(X, y)
    assert "Convergence after" in capsys.readouterr().out


def test_compute_score_does_not_change_fit():
    X, y = make_data()
    off = BayesianRidge(compute_score=False).fit(X, y)
    on = BayesianRidge(compute_score=True).fit(X, y)
    assert len(off.scores_) == 0
    assert on.scores_.shape == (on.n_iter_ + 1,)
    assert_array_equal(off.coef_, on.coef_)


# --------------------------------------------------------------------------
# Intercept
# --------------------------------------------------------------------------


def test_intercept_equals_manual_centering():
    X, y = make_data()
    X, y = X + [1, -2, 3, 10], y + 5
    model = BayesianRidge().fit(X, y)
    centered = BayesianRidge(fit_intercept=False).fit(X - X.mean(0), y - y.mean())
    assert_allclose(model.coef_, centered.coef_)
    assert_allclose(model.sigma_, centered.sigma_, atol=1e-12)
    assert_allclose(model.X_offset_, X.mean(axis=0))
    assert_array_equal(model.X_scale_, np.ones(4))
    assert_allclose(model.intercept_, y.mean() - X.mean(axis=0) @ model.coef_)


def test_no_intercept():
    X, y = make_data()
    model = BayesianRidge(fit_intercept=False).fit(X + 1, y + 5)
    assert model.intercept_ == 0.0
    assert_array_equal(model.X_offset_, np.zeros(4))


# --------------------------------------------------------------------------
# Sample weights
# --------------------------------------------------------------------------


@pytest.mark.parametrize("fit_intercept", [True, False])
def test_unit_weights_are_neutral(fit_intercept):
    X, y = make_data()
    a = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    b = BayesianRidge(fit_intercept=fit_intercept).fit(X, y, np.ones(len(y)))
    for name in ("coef_", "intercept_", "alpha_", "lambda_", "sigma_"):
        assert_allclose(getattr(a, name), getattr(b, name), atol=1e-12)


def test_weighted_offset():
    X, y = make_data()
    sw = np.arange(1, len(y) + 1)
    model = BayesianRidge().fit(X, y, sample_weight=sw)
    x_mean = np.average(X, axis=0, weights=sw)
    assert_allclose(model.X_offset_, x_mean)
    assert_allclose(
        model.intercept_, np.average(y, weights=sw) - x_mean @ model.coef_
    )


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="n_samples is used instead of sum(sample_weight); sklearn issue #16298",
)
@pytest.mark.parametrize("max_weight", [1, 3], ids=["removal", "repetition"])
def test_integer_weights_equal_repetition(max_weight):
    X, y = make_data()
    sw = np.random.RandomState(0).randint(0, max_weight + 1, size=len(y))
    a = BayesianRidge(tol=1e-12).fit(X, y, sample_weight=sw)
    b = BayesianRidge(tol=1e-12).fit(X.repeat(sw, axis=0), y.repeat(sw))
    assert_allclose([a.alpha_, a.lambda_], [b.alpha_, b.lambda_], rtol=1e-6)
    assert_allclose(a.coef_, b.coef_, rtol=1e-6)


# --------------------------------------------------------------------------
# Prediction
# --------------------------------------------------------------------------


def test_predict_mean():
    X, y = make_data()
    model = BayesianRidge().fit(X, y + 5)
    X_new = np.random.RandomState(1).normal(size=(7, 4))
    expected = X_new @ model.coef_ + model.intercept_
    assert_allclose(model.predict(X_new), expected)
    assert_allclose(model.predict(sp.csr_matrix(X_new)), expected)
    mean, std = model.predict(X_new, return_std=True)
    assert_allclose(mean, expected)
    assert std.shape == (7,)


def test_predict_std_formula():
    X, y = make_data()
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    X_new = np.random.RandomState(1).normal(size=(7, 4))
    _, cov = posterior(X, y, model.alpha_, model.lambda_)
    expected = [np.sqrt(1 / model.alpha_ + x @ cov @ x) for x in X_new]
    assert_allclose(model.predict(X_new, return_std=True)[1], expected)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="predict does not subtract X_offset_ before using sigma_",
)
def test_predict_std_is_translation_invariant():
    X, y = make_data()
    _, std = BayesianRidge().fit(X, y).predict(X, return_std=True)
    _, shifted = BayesianRidge().fit(X + 100, y).predict(X + 100, return_std=True)
    assert_allclose(shifted, std, rtol=1e-6)


@pytest.mark.xfail(
    strict=True,
    raises=(ValueError, TypeError),
    reason="predict documents sparse X, but return_std uses np.dot on it",
)
def test_predict_std_sparse():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    _, std = model.predict(sp.csr_matrix(X), return_std=True)
    assert_allclose(std, model.predict(X, return_std=True)[1])


# --------------------------------------------------------------------------
# Degenerate data
# --------------------------------------------------------------------------


@pytest.mark.parametrize("shape", SHAPES)
def test_constant_target(shape):
    X, _ = make_data(*shape)
    model = BayesianRidge().fit(X, np.full(shape[0], 2.5))
    mean, std = model.predict(X, return_std=True)
    assert_allclose(model.coef_, 0, atol=1e-10)
    assert_allclose(mean, 2.5)
    assert np.all(std < 0.01)


def test_collinear_and_constant_features():
    X, y = make_data(n_features=2)
    X = np.c_[X, X[:, 0], np.full(len(y), 3.0)]
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_[0], model.coef_[2])  # ridge shares the weight
    assert_allclose(model.coef_[3], 0, atol=1e-10)
    assert np.all(np.isfinite(model.sigma_))


def test_single_sample():
    model = BayesianRidge().fit([[1.0, 2.0]], [3.0])
    assert_allclose(model.coef_, 0, atol=1e-12)
    assert_allclose(model.predict([[1.0, 2.0]]), 3.0)


# --------------------------------------------------------------------------
# Input handling
# --------------------------------------------------------------------------


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
@pytest.mark.parametrize("shape", SHAPES)
def test_dtype_preserved(shape, dtype):
    X, y = make_data(*shape)
    sw = np.ones(len(y))
    model = BayesianRidge(compute_score=True).fit(X.astype(dtype), y, sw)
    assert model.coef_.dtype == dtype
    assert model.sigma_.dtype == dtype
    mean, std = model.predict(X.astype(dtype), return_std=True)
    assert mean.dtype == dtype
    assert std.dtype == dtype


def test_float32_agrees_with_float64():
    X, y = make_data()
    a = BayesianRidge().fit(X.astype(np.float32), y)
    b = BayesianRidge().fit(X, y)
    assert_allclose(a.coef_, b.coef_, rtol=1e-4)
    assert_allclose(a.alpha_, b.alpha_, rtol=1e-4)


def test_inputs_not_modified_by_default():
    X, y = make_data()
    X, y = X + 1, y + 1
    sw = np.linspace(1, 2, len(y))
    copies = X.copy(), y.copy(), sw.copy()
    BayesianRidge().fit(X, y, sample_weight=sw)
    for array, copy in zip((X, y, sw), copies):
        assert_array_equal(array, copy)


def test_copy_X_false_gives_same_fit():
    X, y = make_data()
    expected = BayesianRidge().fit(X + 1, y)
    model = BayesianRidge(copy_X=False).fit(X + 1, y)
    assert_allclose(model.coef_, expected.coef_)
    assert_allclose(model.intercept_, expected.intercept_)


def test_feature_names():
    pd = pytest.importorskip("pandas")
    X, y = make_data()
    model = BayesianRidge().fit(pd.DataFrame(X, columns=list("abcd")), y)
    assert model.n_features_in_ == 4
    assert_array_equal(model.feature_names_in_, list("abcd"))


@pytest.mark.parametrize(
    "X, y, match",
    [
        ([[1.0], [np.nan]], [1, 2], "NaN"),
        ([[1.0], [2.0]], [1, np.inf], "infinity"),
        ([[1.0], [2.0]], [1, 2, 3], "inconsistent numbers of samples"),
        ([1.0, 2.0], [1, 2], "Expected 2D array"),
        ([[1.0], [2.0]], [[1, 2], [3, 4]], "1d array"),
    ],
)
def test_invalid_data(X, y, match):
    with pytest.raises(ValueError, match=match):
        BayesianRidge().fit(X, y)


def test_sparse_fit_rejected():
    X, y = make_data()
    with pytest.raises(TypeError, match="[Ss]parse"):
        BayesianRidge().fit(sp.csr_matrix(X), y)


def test_wrong_number_of_features_at_predict():
    X, y = make_data()
    with pytest.raises(ValueError, match="expecting 4 features"):
        BayesianRidge().fit(X, y).predict(X[:, :3])


@pytest.mark.parametrize(
    "name, value",
    [("max_iter", 0), ("max_iter", 1.5), ("tol", 0), ("compute_score", "yes")]
    + [("fit_intercept", "yes"), ("copy_X", "yes")]
    + [
        (name, -1)
        for name in "alpha_1 alpha_2 lambda_1 lambda_2 alpha_init lambda_init".split()
    ],
)
def test_invalid_parameters(name, value):
    X, y = make_data()
    with pytest.raises(InvalidParameterError, match=f"'{name}' parameter"):
        BayesianRidge(**{name: value}).fit(X, y)
