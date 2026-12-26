"""Tests for sklearn.linear_model.BayesianRidge.

Expected values come from dense NumPy/SciPy formulas written here, not from
the estimator's own SVD-based code.

Model: y ~ N(Xw, I/alpha), w ~ N(0, I/lambda), with Gamma hyperpriors on alpha
and lambda. The intercept is handled by centering X and y.

Tests marked ``xfail(strict=True)`` describe behaviour that is mathematically
expected but not provided by scikit-learn 1.6.1. If one starts passing, pytest
reports a failure so that the marker can be removed.
"""

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from scipy import sparse, stats

from sklearn.base import clone
from sklearn.exceptions import NotFittedError
from sklearn.linear_model import BayesianRidge, LinearRegression, Ridge

# Tall data takes one branch of the coefficient update, the others take another.
SHAPES = [(40, 5), (8, 8), (10, 25)]
PRIORS = ("alpha_1", "alpha_2", "lambda_1", "lambda_2")


def make_data(n_samples=40, n_features=5, noise=0.5, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n_samples, n_features))
    w = rng.normal(size=n_features)
    y = X @ w + 2.0 + noise * rng.normal(size=n_samples)
    return X, y


def centered(X, y, fit_intercept=True):
    if not fit_intercept:
        return X, y
    return X - X.mean(axis=0), y - y.mean()


def posterior(X, y, alpha, lam):
    """Posterior mean and covariance of w.

    The mean is solved as augmented least squares, which stays accurate when
    lam / alpha is tiny and X is rank deficient.
    """
    penalty = np.eye(X.shape[1])
    A = np.vstack([X, np.sqrt(lam / alpha) * penalty])
    mean = np.linalg.lstsq(A, np.concatenate([y, 0 * penalty[0]]), rcond=None)[0]
    cov = np.linalg.inv(lam * penalty + alpha * X.T @ X)
    return mean, cov


def log_evidence(X, y, alpha, lam, a1=1e-6, a2=1e-6, l1=1e-6, l2=1e-6):
    """log N(y | 0, I/alpha + XX'/lambda) plus unnormalised log hyperpriors."""
    cov_y = np.eye(len(y)) / alpha + X @ X.T / lam
    likelihood = stats.multivariate_normal(cov=cov_y).logpdf(y)
    return likelihood + a1 * np.log(alpha) - a2 * alpha + l1 * np.log(lam) - l2 * lam


def mackay_update(X, y, alpha, lam, a1, a2, l1, l2):
    """One MacKay (1992) update of (alpha, lambda)."""
    mean, cov = posterior(X, y, alpha, lam)
    gamma = X.shape[1] - lam * np.trace(cov)
    new_lam = (gamma + 2 * l1) / (mean @ mean + 2 * l2)
    new_alpha = (len(y) - gamma + 2 * a1) / (np.sum((y - X @ mean) ** 2) + 2 * a2)
    return new_alpha, new_lam


# Correctness against reference formulas


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("fit_intercept", [True, False])
def test_coef_and_intercept_match_posterior_mean(shape, fit_intercept):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    Xc, yc = centered(X, y, fit_intercept)
    mean, _ = posterior(Xc, yc, model.alpha_, model.lambda_)

    assert_allclose(model.coef_, mean, rtol=1e-8, atol=1e-10)
    intercept = y.mean() - X.mean(axis=0) @ mean if fit_intercept else 0.0
    assert_allclose(model.intercept_, intercept, atol=1e-10)
    assert_allclose(model.predict(X), X @ mean + intercept, atol=1e-8)


@pytest.mark.parametrize("shape", SHAPES)
def test_coef_matches_ridge_at_estimated_penalty(shape):
    X, y = make_data(*shape)
    model = BayesianRidge().fit(X, y)
    ridge = Ridge(alpha=model.lambda_ / model.alpha_, solver="cholesky").fit(X, y)

    assert_allclose(model.coef_, ridge.coef_, rtol=1e-8)
    assert_allclose(model.intercept_, ridge.intercept_, rtol=1e-8)


@pytest.mark.parametrize("shape", [(40, 5), (8, 8)])
def test_sigma_is_posterior_covariance(shape):
    X, y = make_data(*shape)
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)

    assert_allclose(model.sigma_, cov, rtol=1e-7, atol=1e-12)


@pytest.mark.xfail(
    strict=True,
    reason="sigma_ uses a thin SVD and drops the 1/lambda variance in the "
    "null space of X when n_features > n_samples",
)
def test_sigma_is_posterior_covariance_wide_data():
    X, y = make_data(10, 25)
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)

    assert_allclose(model.sigma_, cov, rtol=1e-7, atol=1e-12)


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("fit_intercept", [True, False])
def test_iterations_match_reference_implementation(shape, fit_intercept):
    X, y = make_data(*shape)
    priors = (0.3, 0.7, 0.5, 0.2)
    tol = 1e-4
    model = BayesianRidge(
        **dict(zip(PRIORS, priors)),
        tol=tol,
        fit_intercept=fit_intercept,
        compute_score=True,
    ).fit(X, y)

    Xc, yc = centered(X, y, fit_intercept)
    alpha, lam = 1 / np.var(yc), 1.0
    previous, scores = None, []
    for n_iter in range(1, 301):
        mean, _ = posterior(Xc, yc, alpha, lam)
        scores.append(log_evidence(Xc, yc, alpha, lam, *priors))
        alpha, lam = mackay_update(Xc, yc, alpha, lam, *priors)
        if previous is not None and np.abs(previous - mean).sum() < tol:
            break
        previous = mean
    scores.append(log_evidence(Xc, yc, alpha, lam, *priors))

    assert model.n_iter_ == n_iter
    assert_allclose(model.alpha_, alpha, rtol=1e-7)
    assert_allclose(model.lambda_, lam, rtol=1e-7)
    # The last entry is checked separately below.
    assert len(model.scores_) == len(scores)
    assert_allclose(model.scores_[:-1], scores[:-1], rtol=1e-7)


@pytest.mark.xfail(
    strict=True,
    reason="the final score is computed with the previous iteration's coef_, "
    "not the final one",
)
def test_final_score_is_evidence_of_fitted_model():
    X, y = make_data()
    model = BayesianRidge(max_iter=1, fit_intercept=False, compute_score=True)
    model.fit(X, y)

    expected = log_evidence(X, y, model.alpha_, model.lambda_)
    assert_allclose(model.scores_[-1], expected, rtol=1e-7)


@pytest.mark.parametrize("shape", SHAPES)
def test_initial_values_are_used(shape):
    X, y = make_data(*shape)
    model = BayesianRidge(
        alpha_init=3.0, lambda_init=7.0, max_iter=1, compute_score=True
    ).fit(X, y)
    Xc, yc = centered(X, y)
    alpha, lam = mackay_update(Xc, yc, 3.0, 7.0, 1e-6, 1e-6, 1e-6, 1e-6)

    assert_allclose(model.scores_[0], log_evidence(Xc, yc, 3.0, 7.0))
    assert_allclose([model.alpha_, model.lambda_], [alpha, lam])
    assert_allclose(model.coef_, posterior(Xc, yc, alpha, lam)[0])


def test_converged_hyperparameters_maximise_evidence():
    X, y = make_data(60, 4)
    model = BayesianRidge(tol=1e-12, max_iter=1000).fit(X, y)
    Xc, yc = centered(X, y)
    best = log_evidence(Xc, yc, model.alpha_, model.lambda_)

    for fa, fl in [(1.02, 1), (0.98, 1), (1, 1.02), (1, 0.98)]:
        assert log_evidence(Xc, yc, fa * model.alpha_, fl * model.lambda_) < best


@pytest.mark.parametrize("name, attribute", [("alpha", "alpha_"), ("lambda", "lambda_")])
def test_strong_gamma_prior_pins_precision(name, attribute):
    X, y = make_data()
    # Gamma(shape=5s, rate=s) concentrates at 5 as s grows.
    model = BayesianRidge(**{f"{name}_1": 5e12, f"{name}_2": 1e12}).fit(X, y)

    assert_allclose(getattr(model, attribute), 5.0, rtol=1e-6)


# Statistical behaviour


def test_recovers_coefficients_and_noise_precision():
    X, y = make_data(5000, 5, noise=0.5, seed=3)
    model = BayesianRidge().fit(X, y)
    ols = LinearRegression().fit(X, y)

    assert_allclose(model.coef_, ols.coef_, rtol=1e-2, atol=1e-3)
    assert_allclose(model.alpha_, 1 / 0.5**2, rtol=0.05)


def test_pure_noise_is_strongly_shrunk():
    rng = np.random.default_rng(0)
    X, y = rng.normal(size=(50, 20)), rng.normal(size=50)
    model = BayesianRidge().fit(X, y)
    ols = LinearRegression().fit(X, y)

    assert np.linalg.norm(model.coef_) < 0.5 * np.linalg.norm(ols.coef_)


# Predictive standard deviation


def test_predict_return_std_without_intercept():
    X, y = make_data()
    X_new = make_data(7, 5, seed=1)[0]
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    mean, std = model.predict(X_new, return_std=True)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)

    assert_array_equal(mean, model.predict(X_new))
    assert_allclose(std**2, 1 / model.alpha_ + np.sum(X_new @ cov * X_new, axis=1))
    assert np.all(std >= np.sqrt(1 / model.alpha_))


def test_std_grows_away_from_training_data():
    X, y = make_data()
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    direction = np.ones((1, X.shape[1]))
    stds = [model.predict(k * direction, return_std=True)[1][0] for k in (0, 1, 10)]

    assert stds[0] < stds[1] < stds[2]


@pytest.mark.xfail(
    strict=True,
    reason="predict(return_std=True) does not subtract X_offset_ from X, so "
    "the std depends on where the feature origin is",
)
def test_std_is_invariant_to_feature_translation():
    X, y = make_data()
    _, std = BayesianRidge().fit(X, y).predict(X, return_std=True)
    _, shifted = BayesianRidge().fit(X + 100, y).predict(X + 100, return_std=True)

    assert_allclose(shifted, std, rtol=1e-6)


# Invariances


def test_mean_is_invariant_to_translation():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    moved = BayesianRidge().fit(X + 10, y - 4)

    assert_allclose(moved.coef_, model.coef_)
    assert_allclose(moved.predict(X + 10), model.predict(X) - 4)


@pytest.mark.parametrize("shape", SHAPES)
def test_sample_and_feature_order_do_not_matter(shape):
    X, y = make_data(*shape)
    rows = np.random.default_rng(1).permutation(shape[0])
    cols = np.random.default_rng(2).permutation(shape[1])
    model = BayesianRidge().fit(X, y)
    permuted = BayesianRidge().fit(X[rows][:, cols], y[rows])

    assert_allclose(permuted.coef_, model.coef_[cols])
    assert_allclose(permuted.alpha_, model.alpha_)
    assert_allclose(permuted.lambda_, model.lambda_)


# Sample weights


def test_unit_and_none_sample_weight_agree():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    weighted = BayesianRidge().fit(X, y, sample_weight=np.ones(len(y)))

    assert_allclose(weighted.coef_, model.coef_)
    assert_allclose(weighted.alpha_, model.alpha_)
    assert_allclose(weighted.lambda_, model.lambda_)


@pytest.mark.parametrize("shape", SHAPES)
def test_weighted_coef_matches_weighted_ridge(shape):
    X, y = make_data(*shape)
    weight = np.random.default_rng(1).uniform(0.1, 3, size=shape[0])
    model = BayesianRidge().fit(X, y, sample_weight=weight)
    ridge = Ridge(alpha=model.lambda_ / model.alpha_, solver="cholesky")
    ridge.fit(X, y, sample_weight=weight)

    assert_allclose(model.coef_, ridge.coef_, rtol=1e-8)
    assert_allclose(model.intercept_, ridge.intercept_, rtol=1e-8)


@pytest.mark.xfail(
    strict=True,
    reason="alpha_ is updated with the number of rows, not the sum of weights",
)
@pytest.mark.parametrize("weight_value", [0, 2])
def test_integer_sample_weight_equals_repetition(weight_value):
    X, y = make_data(20, 3)
    weight = np.ones(20, dtype=int)
    weight[:8] = weight_value
    weighted = BayesianRidge(tol=1e-10).fit(X, y, sample_weight=weight)
    repeated = BayesianRidge(tol=1e-10).fit(
        np.repeat(X, weight, axis=0), np.repeat(y, weight)
    )

    assert_allclose(weighted.alpha_, repeated.alpha_, rtol=1e-6)
    assert_allclose(weighted.coef_, repeated.coef_, rtol=1e-6)


def test_wrong_sample_weight_length_raises():
    X, y = make_data()
    with pytest.raises(ValueError):
        BayesianRidge().fit(X, y, sample_weight=np.ones(len(y) - 1))


# Iteration control and fitted attributes


def test_max_iter_tol_and_verbose(capsys):
    X, y = make_data()
    assert BayesianRidge(max_iter=1).fit(X, y).n_iter_ == 1
    # Convergence is first checked on the second iteration.
    assert BayesianRidge(tol=1e10, verbose=True).fit(X, y).n_iter_ == 2
    assert "Convergence after" in capsys.readouterr().out

    BayesianRidge().fit(X, y)
    assert capsys.readouterr().out == ""


def test_scores_only_filled_when_requested():
    X, y = make_data()
    assert len(BayesianRidge().fit(X, y).scores_) == 0

    model = BayesianRidge(compute_score=True).fit(X, y)
    assert model.scores_.shape == (model.n_iter_ + 1,)
    assert np.all(np.isfinite(model.scores_))


@pytest.mark.parametrize("shape", SHAPES)
def test_fitted_attribute_shapes(shape):
    X, y = make_data(*shape)
    model = BayesianRidge().fit(X, y)

    assert model.coef_.shape == (shape[1],)
    assert model.sigma_.shape == (shape[1], shape[1])
    assert_allclose(model.sigma_, model.sigma_.T)
    assert np.linalg.eigvalsh(model.sigma_).min() > -1e-12
    assert model.n_features_in_ == shape[1]
    assert_allclose(model.X_offset_, X.mean(axis=0))
    assert_array_equal(model.X_scale_, np.ones(shape[1]))
    assert model.alpha_ > 0 and model.lambda_ > 0


# Degenerate data


@pytest.mark.parametrize("shape", SHAPES)
def test_constant_target(shape):
    X = make_data(*shape)[0]
    model = BayesianRidge().fit(X, np.full(shape[0], 4.0))
    mean, std = model.predict(X, return_std=True)

    assert_allclose(mean, 4.0)
    assert_allclose(model.coef_, 0, atol=1e-12)
    assert np.all(np.isfinite(std))


def test_constant_and_duplicated_features():
    X, y = make_data(30, 2)
    X = np.column_stack([X, X[:, 0], np.full(30, 3.0)])
    model = BayesianRidge().fit(X, y)

    assert_allclose(model.coef_[0], model.coef_[2])
    assert_allclose(model.coef_[3], 0, atol=1e-10)
    assert np.all(np.isfinite(model.sigma_))


# Input handling and estimator API


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
@pytest.mark.parametrize("shape", SHAPES)
def test_dtype_is_preserved(dtype, shape):
    X, y = make_data(*shape)
    X, y = X.astype(dtype), y.astype(dtype)
    model = BayesianRidge().fit(X, y)
    mean, std = model.predict(X, return_std=True)

    for value in (model.coef_, model.sigma_, mean, std):
        assert value.dtype == dtype


def test_integer_and_list_input():
    X = [[0, 1], [1, 0], [2, 3], [3, 2], [4, 4]]
    y = [1, 2, 3, 5, 8]
    from_list = BayesianRidge().fit(X, y)
    from_float = BayesianRidge().fit(np.array(X, float), np.array(y, float))

    assert_allclose(from_list.coef_, from_float.coef_)


@pytest.mark.parametrize("sample_weight", [None, np.linspace(1, 2, 40)])
def test_copy_X_true_leaves_inputs_unchanged(sample_weight):
    X, y = make_data()
    X_before, y_before = X.copy(), y.copy()
    BayesianRidge().fit(X, y, sample_weight=sample_weight)

    assert_array_equal(X, X_before)
    assert_array_equal(y, y_before)


def test_copy_X_false_gives_same_fit():
    X, y = make_data()
    expected = BayesianRidge().fit(X, y)
    model = BayesianRidge(copy_X=False).fit(X.copy(), y)

    assert_allclose(model.coef_, expected.coef_)


@pytest.mark.parametrize(
    "params",
    [{"max_iter": 0}, {"max_iter": 1.5}, {"tol": 0}, {"alpha_init": -1.0},
     {"lambda_init": -1.0}, {"compute_score": "yes"}, {"fit_intercept": "no"}]
    + [{name: -1e-3} for name in PRIORS],
)
def test_invalid_parameters_raise(params):
    X, y = make_data()
    with pytest.raises(ValueError, match=next(iter(params))):
        BayesianRidge(**params).fit(X, y)


@pytest.mark.parametrize(
    "X, y",
    [
        ([[np.nan], [1.0]], [1.0, 2.0]),
        ([[np.inf], [1.0]], [1.0, 2.0]),
        ([[0.0], [1.0]], [np.nan, 2.0]),
        ([0.0, 1.0], [1.0, 2.0]),
        ([[0.0], [1.0]], [1.0, 2.0, 3.0]),
        ([[0.0], [1.0]], [[1.0, 2.0], [3.0, 4.0]]),
    ],
)
def test_invalid_data_raises(X, y):
    with pytest.raises(ValueError):
        BayesianRidge().fit(X, y)


def test_sparse_input_is_rejected():
    X, y = make_data()
    with pytest.raises(TypeError, match="[Ss]parse"):
        BayesianRidge().fit(sparse.csr_matrix(X), y)


def test_predict_errors():
    X, y = make_data()
    with pytest.raises(NotFittedError):
        BayesianRidge().predict(X)
    with pytest.raises(ValueError, match="features"):
        BayesianRidge().fit(X, y).predict(X[:, :-1])


def test_clone_and_refit_are_deterministic():
    X, y = make_data()
    model = BayesianRidge(alpha_1=0.1, compute_score=True)
    first = model.fit(X, y).coef_.copy()

    assert clone(model).get_params() == model.get_params()
    assert_array_equal(model.fit(X, y).coef_, first)
    assert_array_equal(clone(model).fit(X, y).coef_, first)
