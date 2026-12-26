"""Tests for sklearn.linear_model.BayesianRidge.

Expected values come from dense NumPy/SciPy formulas, not from the SVD code
under test. Tests marked ``xfail(strict=True)`` describe correct behaviour that
the installed version (1.6.1) does not provide.
"""

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from scipy.stats import multivariate_normal

from sklearn.base import clone
from sklearn.datasets import make_regression
from sklearn.exceptions import NotFittedError
from sklearn.linear_model import BayesianRidge, Ridge
from sklearn.utils.estimator_checks import parametrize_with_checks

# tall, square and wide problems take different branches in the implementation
SHAPES = [(40, 5), (8, 8), (6, 15)]
PRIORS = dict(alpha_1=0.3, alpha_2=0.7, lambda_1=1.1, lambda_2=0.5)


def make_data(n_samples=40, n_features=5, noise=0.5, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n_samples, n_features))
    w = rng.normal(size=n_features)
    y = X @ w + 2.0 + noise * rng.normal(size=n_samples)
    return X, y


def center(X, y, fit_intercept):
    if fit_intercept:
        return X - X.mean(axis=0), y - y.mean()
    return X, y


def posterior(X, y, alpha, lambda_):
    """Gaussian posterior of the weights for already centered data."""
    sigma = np.linalg.inv(alpha * X.T @ X + lambda_ * np.eye(X.shape[1]))
    return alpha * sigma @ X.T @ y, sigma


def log_evidence(X, y, alpha, lambda_, p):
    """log p(y | alpha, lambda) plus the Gamma hyperprior terms."""
    cov = np.eye(len(y)) / alpha + X @ X.T / lambda_
    return (
        multivariate_normal(np.zeros(len(y)), cov).logpdf(y)
        + p["alpha_1"] * np.log(alpha)
        - p["alpha_2"] * alpha
        + p["lambda_1"] * np.log(lambda_)
        - p["lambda_2"] * lambda_
    )


# ---------------------------------------------------------------- mathematics


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_coef_is_posterior_mean(shape, fit_intercept):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    Xc, yc = center(X, y, fit_intercept)
    coef, _ = posterior(Xc, yc, model.alpha_, model.lambda_)

    assert_allclose(model.coef_, coef, rtol=1e-7, atol=1e-10)
    intercept = y.mean() - X.mean(axis=0) @ coef if fit_intercept else 0.0
    assert_allclose(model.intercept_, intercept, rtol=1e-7, atol=1e-10)
    assert_allclose(model.predict(X), X @ model.coef_ + model.intercept_)


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("shape", SHAPES[:2])
def test_sigma_is_posterior_covariance(shape, fit_intercept):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    Xc, yc = center(X, y, fit_intercept)
    _, sigma = posterior(Xc, yc, model.alpha_, model.lambda_)
    assert_allclose(model.sigma_, sigma, rtol=1e-6, atol=1e-10)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="BUG: with n_features > n_samples, sigma_ comes from a thin SVD and "
    "drops the 1/lambda_ variance in the null space of X",
)
def test_sigma_is_posterior_covariance_wide():
    X, y = make_data(6, 15)
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    _, sigma = posterior(X, y, model.alpha_, model.lambda_)
    assert_allclose(model.sigma_, sigma, rtol=1e-6, atol=1e-10)


@pytest.mark.parametrize("shape", SHAPES)
def test_hyperparameters_satisfy_mackay_fixed_point(shape):
    X, y = make_data(*shape, noise=1.0)
    model = BayesianRidge(tol=1e-12, max_iter=10_000, **PRIORS).fit(X, y)
    assert model.n_iter_ < model.max_iter
    Xc, yc = center(X, y, True)
    eig = np.clip(np.linalg.eigvalsh(Xc.T @ Xc), 0, None)
    a, lam = model.alpha_, model.lambda_
    gamma = np.sum(a * eig / (lam + a * eig))
    rss = np.sum((yc - Xc @ model.coef_) ** 2)

    expected_lambda = (gamma + 2 * PRIORS["lambda_1"]) / (
        np.sum(model.coef_**2) + 2 * PRIORS["lambda_2"]
    )
    expected_alpha = (len(y) - gamma + 2 * PRIORS["alpha_1"]) / (
        rss + 2 * PRIORS["alpha_2"]
    )
    assert_allclose(lam, expected_lambda, rtol=1e-6)
    assert_allclose(a, expected_alpha, rtol=1e-6)


@pytest.mark.parametrize("fit_intercept", [True, False])
@pytest.mark.parametrize("shape", SHAPES)
def test_scores_match_log_marginal_likelihood(shape, fit_intercept):
    X, y = make_data(*shape)
    model = BayesianRidge(
        compute_score=True,
        fit_intercept=fit_intercept,
        alpha_init=0.8,
        lambda_init=2.5,
        **PRIORS,
    ).fit(X, y)
    Xc, yc = center(X, y, fit_intercept)

    assert isinstance(model.scores_, np.ndarray)
    assert model.scores_.shape == (model.n_iter_ + 1,)
    assert_allclose(model.scores_[0], log_evidence(Xc, yc, 0.8, 2.5, PRIORS))


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="BUG: the last entry of scores_ uses the coef_ of the previous "
    "iteration (the local coef_ instead of self.coef_)",
)
def test_final_score_matches_returned_model():
    X, y = make_data()
    # stopping after one iteration makes the stale coefficients clearly visible
    model = BayesianRidge(max_iter=1, compute_score=True, lambda_init=100.0).fit(X, y)
    Xc, yc = center(X, y, True)
    priors = {k: model.get_params()[k] for k in PRIORS}
    expected = log_evidence(Xc, yc, model.alpha_, model.lambda_, priors)
    assert_allclose(model.scores_[-1], expected)


def test_default_initial_values():
    X, y = make_data()
    model = BayesianRidge(compute_score=True).fit(X, y)
    Xc, yc = center(X, y, True)
    priors = {k: model.get_params()[k] for k in PRIORS}
    expected = log_evidence(Xc, yc, 1 / np.var(y), 1.0, priors)
    assert_allclose(model.scores_[0], expected)


def test_score_improves_on_well_conditioned_data():
    # Monotonicity is not guaranteed in general (see the class notes); this
    # checks a well behaved, fixed dataset.
    X, y = make_data(100, 5)
    model = BayesianRidge(compute_score=True, tol=1e-10).fit(X, y)
    assert np.all(np.diff(model.scores_) >= -1e-8)


def test_matches_ridge_with_learned_penalty():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    ridge = Ridge(alpha=model.lambda_ / model.alpha_).fit(X, y)
    assert_allclose(model.coef_, ridge.coef_)
    assert_allclose(model.intercept_, ridge.intercept_)


def test_recovers_generating_parameters():
    rng = np.random.default_rng(42)
    X = rng.normal(size=(5000, 4))
    w = np.array([1.5, -2.0, 0.0, 0.5])
    y = X @ w - 3.0 + 0.5 * rng.normal(size=5000)
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_, w, atol=0.03)
    assert_allclose(model.intercept_, -3.0, atol=0.03)
    assert_allclose(model.alpha_, 1 / 0.5**2, rtol=0.05)


# -------------------------------------------------------------- predictive std


@pytest.mark.parametrize("fit_intercept", [True, False])
def test_return_std_formula(fit_intercept):
    # With centered X this is correct whether or not X_offset_ is subtracted.
    X, y = make_data()
    X -= X.mean(axis=0)
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    X_new = make_data(seed=1)[0]
    mean, std = model.predict(X_new, return_std=True)

    var = np.einsum("ij,jk,ik->i", X_new, model.sigma_, X_new)
    assert_allclose(std, np.sqrt(var + 1 / model.alpha_))
    assert_array_equal(mean, model.predict(X_new))
    assert np.all(std >= np.sqrt(1 / model.alpha_))


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="BUG: predict(return_std=True) does not subtract X_offset_, so the "
    "std depends on the origin of the features",
)
def test_return_std_invariant_to_feature_shift():
    X, y = make_data()
    base = BayesianRidge().fit(X, y)
    shifted = BayesianRidge().fit(X + 100.0, y)
    mean_a, std_a = base.predict(X, return_std=True)
    mean_b, std_b = shifted.predict(X + 100.0, return_std=True)
    assert_allclose(mean_a, mean_b)
    assert_allclose(std_a, std_b)


# -------------------------------------------------------------- sample weights


@pytest.mark.parametrize("fit_intercept", [True, False])
def test_unit_sample_weight_is_noop(fit_intercept):
    X, y = make_data()
    a = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    b = BayesianRidge(fit_intercept=fit_intercept).fit(
        X, y, sample_weight=np.ones(len(y))
    )
    assert_allclose(a.coef_, b.coef_)
    assert_allclose(a.intercept_, b.intercept_)
    assert_allclose(a.alpha_, b.alpha_)
    assert_allclose(a.lambda_, b.lambda_)


def test_weighted_coef_is_weighted_posterior_mean():
    X, y = make_data()
    sw = np.random.default_rng(3).uniform(0.1, 3.0, size=len(y))
    model = BayesianRidge().fit(X, y, sample_weight=sw)
    x_mean = np.average(X, axis=0, weights=sw)
    y_mean = np.average(y, weights=sw)
    root = np.sqrt(sw)
    coef, _ = posterior(
        (X - x_mean) * root[:, None],
        (y - y_mean) * root,
        model.alpha_,
        model.lambda_,
    )
    assert_allclose(model.coef_, coef)
    assert_allclose(model.intercept_, y_mean - x_mean @ coef)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="BUG: the alpha_ update counts rows instead of sum(sample_weight)",
)
@pytest.mark.parametrize("low, high", [(1, 4), (0, 2)], ids=["repeat", "drop"])
def test_integer_sample_weight_equals_repetition(low, high):
    X, y = make_data(noise=2.0)
    sw = np.random.default_rng(4).integers(low, high, size=len(y))
    params = dict(tol=1e-10, max_iter=1000)
    weighted = BayesianRidge(**params).fit(X, y, sample_weight=sw)
    repeated = BayesianRidge(**params).fit(
        np.repeat(X, sw, axis=0), np.repeat(y, sw)
    )
    assert_allclose(weighted.alpha_, repeated.alpha_, rtol=1e-6)
    assert_allclose(weighted.coef_, repeated.coef_, rtol=1e-6)


def test_sample_weight_wrong_length():
    X, y = make_data()
    with pytest.raises(ValueError, match="sample_weight"):
        BayesianRidge().fit(X, y, sample_weight=np.ones(len(y) - 1))


# ------------------------------------------------------- iteration and options


def test_max_iter_and_tol_control_stopping():
    X, y = make_data(noise=3.0)
    assert BayesianRidge(max_iter=1).fit(X, y).n_iter_ == 1
    assert BayesianRidge(max_iter=3, tol=1e-300).fit(X, y).n_iter_ <= 3
    # the first iteration has nothing to compare with, so at least two run
    assert BayesianRidge(tol=1e10).fit(X, y).n_iter_ == 2


@pytest.mark.parametrize("verbose", [True, False])
def test_verbose(verbose, capsys):
    X, y = make_data()
    BayesianRidge(verbose=verbose).fit(X, y)
    assert ("Convergence after" in capsys.readouterr().out) is verbose


def test_compute_score_does_not_change_solution():
    X, y = make_data()
    a = BayesianRidge().fit(X, y)
    b = BayesianRidge(compute_score=True).fit(X, y)
    assert_array_equal(a.coef_, b.coef_)
    assert len(a.scores_) == 0


@pytest.mark.parametrize("copy_X", [True, False])
def test_copy_X(copy_X):
    X, y = make_data()
    X_in, y_in = X.copy(), y.copy()
    model = BayesianRidge(copy_X=copy_X).fit(X_in, y_in)
    assert_array_equal(y_in, y)
    if copy_X:
        assert_array_equal(X_in, X)
    # in-place modification is allowed with copy_X=False, but not a new result
    assert_allclose(model.coef_, BayesianRidge().fit(X, y).coef_)


def test_fitted_attributes():
    X, y = make_data()
    model = BayesianRidge()
    assert model.fit(X, y) is model
    assert model.coef_.shape == (5,)
    assert model.sigma_.shape == (5, 5)
    assert_allclose(model.sigma_, model.sigma_.T)
    assert np.all(np.linalg.eigvalsh(model.sigma_) > 0)
    assert model.alpha_ > 0 and model.lambda_ > 0
    assert model.n_features_in_ == 5
    assert_allclose(model.X_offset_, X.mean(axis=0))
    assert_array_equal(model.X_scale_, np.ones(5))


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_dtype_preserved(dtype):
    X, y = make_data()
    X, y = X.astype(dtype), y.astype(dtype)
    model = BayesianRidge().fit(X, y)
    mean, std = model.predict(X, return_std=True)
    for value in (model.coef_, model.sigma_, mean, std):
        assert value.dtype == dtype


# ------------------------------------------------------- edge cases and inputs


@pytest.mark.parametrize("constant", [0.0, 7.0])
def test_constant_target(constant):
    X, _ = make_data()
    model = BayesianRidge().fit(X, np.full(len(X), constant))
    mean, std = model.predict(X, return_std=True)
    assert_allclose(model.coef_, 0, atol=1e-10)
    assert_allclose(mean, constant)
    assert np.all(np.isfinite(std))


def test_constant_and_duplicate_features():
    X, y = make_data()
    X = np.column_stack([X, X[:, 0], np.ones(len(X))])
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_[0], model.coef_[5])
    assert_allclose(model.coef_[6], 0, atol=1e-10)


@pytest.mark.xfail(
    strict=True,
    raises=ValueError,
    reason="BUG: lambda_init=0 passes validation but compute_score takes log(0)",
)
def test_zero_lambda_init_with_compute_score():
    X, y = make_data()
    BayesianRidge(lambda_init=0, compute_score=True).fit(X, y)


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
        ("verbose", "yes"),
    ],
)
def test_invalid_parameters(name, value):
    X, y = make_data()
    with pytest.raises(ValueError, match=name):
        BayesianRidge(**{name: value}).fit(X, y)


@pytest.mark.parametrize("bad", [np.nan, np.inf])
@pytest.mark.parametrize("target", ["X", "y"])
def test_non_finite_input(bad, target):
    X, y = make_data()
    (X if target == "X" else y)[0] = bad
    with pytest.raises(ValueError, match="NaN|infinity"):
        BayesianRidge().fit(X, y)


def test_predict_errors():
    X, y = make_data()
    with pytest.raises(NotFittedError):
        BayesianRidge().predict(X)
    with pytest.raises(ValueError, match="features"):
        BayesianRidge().fit(X, y).predict(X[:, :3])


def test_clone_and_refit():
    X, y = make_regression(n_samples=30, n_features=4, noise=1.0, random_state=0)
    model = BayesianRidge(tol=1e-5, lambda_init=3.0).fit(X, y)
    assert clone(model).get_params() == model.get_params()
    first = model.coef_.copy()
    assert_array_equal(model.fit(X, y).coef_, first)


def expected_failed_checks(estimator):
    reason = "BUG: the alpha_ update counts rows instead of sum(sample_weight)"
    return {
        "check_sample_weight_equivalence_on_dense_data": reason,
    }


@parametrize_with_checks(
    [BayesianRidge()], expected_failed_checks=expected_failed_checks
)
def test_sklearn_common_checks(estimator, check):
    check(estimator)
