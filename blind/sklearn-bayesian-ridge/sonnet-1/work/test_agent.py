"""Tests for sklearn.linear_model.BayesianRidge (written against 1.6.1).

Expected values come from the textbook model, computed here independently of
the implementation:

    w ~ N(0, I / lambda),   y | X, w ~ N(X w, I / alpha)

with Gamma hyperpriors on alpha and lambda. Tests marked ``xfail(strict=True)``
describe behaviour where the implementation departs from that model (or from
usual scikit-learn conventions). Strict mode makes them fail loudly if the
behaviour changes.
"""

import pickle

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from scipy import optimize, stats

from sklearn.base import clone
from sklearn.exceptions import NotFittedError
from sklearn.linear_model import BayesianRidge, Ridge
from sklearn.utils._param_validation import InvalidParameterError
from sklearn.utils.estimator_checks import parametrize_with_checks

SHAPES = [(60, 5), (8, 8), (10, 25)]  # tall, square, wide


def make_data(n_samples=60, n_features=5, noise=0.5, seed=0):
    rng = np.random.RandomState(seed)
    X = rng.randn(n_samples, n_features)
    w = rng.randn(n_features)
    y = X @ w + 3.0 + noise * rng.randn(n_samples)
    return X, y


def posterior(X, y, alpha, lambda_):
    """Exact Gaussian posterior of the weights (no intercept)."""
    cov = np.linalg.inv(alpha * X.T @ X + lambda_ * np.eye(X.shape[1]))
    return alpha * cov @ X.T @ y, cov


def objective(X, y, alpha, lambda_, a1=1e-6, a2=1e-6, l1=1e-6, l2=1e-6):
    """Log evidence plus the hyperprior terms, via the marginal of y."""
    C = np.eye(len(y)) / alpha + X @ X.T / lambda_
    evidence = stats.multivariate_normal(cov=C).logpdf(y)
    priors = a1 * np.log(alpha) - a2 * alpha + l1 * np.log(lambda_) - l2 * lambda_
    return evidence + priors


# --- Posterior and hyperparameter estimation --------------------------------


@pytest.mark.parametrize("n_samples, n_features", SHAPES)
@pytest.mark.parametrize("fit_intercept", [True, False])
def test_coef_and_intercept_are_posterior_mean(n_samples, n_features, fit_intercept):
    X, y = make_data(n_samples, n_features)
    X = X + 2.0
    model = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)

    x_mean = X.mean(axis=0) if fit_intercept else np.zeros(n_features)
    y_mean = y.mean() if fit_intercept else 0.0
    mean, _ = posterior(X - x_mean, y - y_mean, model.alpha_, model.lambda_)

    assert_allclose(model.coef_, mean, rtol=1e-7)
    assert_allclose(model.intercept_, y_mean - x_mean @ mean, rtol=1e-7)
    assert_allclose(model.X_offset_, x_mean)
    assert_array_equal(model.X_scale_, np.ones(n_features))


def test_sigma_is_posterior_covariance_when_tall():
    X, y = make_data()
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)
    assert_allclose(model.sigma_, cov, rtol=1e-8)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="thin SVD drops the null space of X, where the variance is 1/lambda",
)
def test_sigma_is_posterior_covariance_when_wide():
    X, y = make_data(10, 25)
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)
    assert_allclose(model.sigma_, cov, rtol=1e-6)


@pytest.mark.parametrize(
    "priors",
    [
        {},
        {"alpha_1": 3.0, "alpha_2": 2.0, "lambda_1": 5.0, "lambda_2": 4.0},
    ],
)
def test_hyperparameters_maximize_objective(priors):
    X, y = make_data()
    model = BayesianRidge(
        fit_intercept=False, tol=1e-12, max_iter=1000, **priors
    ).fit(X, y)
    kw = {k[0] + k[-1]: v for k, v in priors.items()}  # alpha_1 -> a1

    res = optimize.minimize(
        lambda t: -objective(X, y, *np.exp(t), **kw),
        x0=[0.0, 0.0],
        method="Nelder-Mead",
        options={"xatol": 1e-9, "fatol": 1e-12, "maxiter": 2000},
    )

    assert res.success
    assert_allclose([model.alpha_, model.lambda_], np.exp(res.x), rtol=1e-5)


def test_noise_and_weight_precision_are_recovered():
    rng = np.random.RandomState(42)
    X = rng.randn(5000, 100)
    w = rng.normal(scale=0.5, size=100)  # lambda = 4
    y = X @ w + rng.normal(scale=0.2, size=5000)  # alpha = 25
    model = BayesianRidge().fit(X, y)

    assert_allclose(model.alpha_, 25.0, rtol=0.1)
    assert_allclose(model.lambda_, 4.0, rtol=0.35)
    assert_allclose(model.coef_, w, atol=0.02)


@pytest.mark.parametrize("fit_intercept", [True, False])
def test_equivalent_to_ridge(fit_intercept):
    X, y = make_data()
    br = BayesianRidge(fit_intercept=fit_intercept).fit(X, y)
    ridge = Ridge(alpha=br.lambda_ / br.alpha_, fit_intercept=fit_intercept).fit(X, y)
    assert_allclose(br.coef_, ridge.coef_)
    assert_allclose(br.intercept_, ridge.intercept_)


def test_strong_lambda_prior_shrinks_coefficients():
    X, y = make_data()
    weak = BayesianRidge().fit(X, y)
    strong = BayesianRidge(lambda_1=1e6, lambda_2=1.0).fit(X, y)
    assert strong.lambda_ > weak.lambda_
    assert np.linalg.norm(strong.coef_) < 0.1 * np.linalg.norm(weak.coef_)


# --- Iteration control and scores -------------------------------------------


def fit_with_scores(n_samples, n_features):
    X, y = make_data(n_samples, n_features)
    model = BayesianRidge(
        compute_score=True, fit_intercept=False, alpha_init=0.7, lambda_init=2.0
    ).fit(X, y)
    return X, y, model


@pytest.mark.parametrize("n_samples, n_features", SHAPES)
def test_first_score_is_objective_at_initial_values(n_samples, n_features):
    X, y, model = fit_with_scores(n_samples, n_features)
    assert isinstance(model.scores_, np.ndarray)
    assert model.scores_.shape == (model.n_iter_ + 1,)
    assert_allclose(model.scores_[0], objective(X, y, 0.7, 2.0))


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="final score mixes the new alpha_/lambda_ with the previous coef_",
)
@pytest.mark.parametrize("n_samples, n_features", SHAPES)
def test_last_score_is_objective_at_final_values(n_samples, n_features):
    X, y, model = fit_with_scores(n_samples, n_features)
    assert_allclose(model.scores_[-1], objective(X, y, model.alpha_, model.lambda_))


def test_scores_increase_on_well_posed_problem():
    # Not guaranteed in general (see the class Notes), but holds for this data.
    X, y = make_data()
    model = BayesianRidge(compute_score=True).fit(X, y)
    assert np.all(np.diff(model.scores_) >= -1e-8)


def test_compute_score_does_not_change_fit():
    X, y = make_data()
    a = BayesianRidge(compute_score=False).fit(X, y)
    b = BayesianRidge(compute_score=True).fit(X, y)
    assert a.scores_ == []
    assert_array_equal(a.coef_, b.coef_)
    assert a.n_iter_ == b.n_iter_


def test_default_initial_values():
    X, y = make_data()
    default = BayesianRidge(compute_score=True).fit(X, y)
    explicit = BayesianRidge(
        compute_score=True,
        alpha_init=1.0 / (np.var(y) + np.finfo(float).eps),
        lambda_init=1.0,
    ).fit(X, y)
    assert_allclose(default.scores_, explicit.scores_)


def test_single_iteration_update():
    X, y = make_data()
    alpha0, lambda0 = 0.5, 3.0
    model = BayesianRidge(
        max_iter=1, fit_intercept=False, alpha_init=alpha0, lambda_init=lambda0
    ).fit(X, y)

    mean, cov = posterior(X, y, alpha0, lambda0)
    gamma = X.shape[1] - lambda0 * np.trace(cov)
    lambda1 = (gamma + 2e-6) / (mean @ mean + 2e-6)
    alpha1 = (len(y) - gamma + 2e-6) / (np.sum((y - X @ mean) ** 2) + 2e-6)

    assert model.n_iter_ == 1
    assert_allclose([model.alpha_, model.lambda_], [alpha1, lambda1])
    assert_allclose(model.coef_, posterior(X, y, alpha1, lambda1)[0])


def test_tol_and_max_iter_control_n_iter():
    X, y = make_data(noise=3.0)
    loose = BayesianRidge(tol=1e6).fit(X, y)
    tight = BayesianRidge(tol=1e-12).fit(X, y)
    assert loose.n_iter_ == 2  # convergence is first checked on the 2nd pass
    assert loose.n_iter_ < tight.n_iter_ < 300
    assert BayesianRidge(tol=1e-12, max_iter=3).fit(X, y).n_iter_ == 3


@pytest.mark.parametrize("verbose", [True, False])
def test_verbose(verbose, capsys):
    X, y = make_data()
    BayesianRidge(verbose=verbose).fit(X, y)
    assert ("Convergence after" in capsys.readouterr().out) is verbose


# --- Prediction -------------------------------------------------------------


def test_predict_mean_and_std_without_intercept():
    X, y = make_data()
    X_new = make_data(7, 5, seed=1)[0]
    model = BayesianRidge(fit_intercept=False).fit(X, y)
    mean, std = model.predict(X_new, return_std=True)
    _, cov = posterior(X, y, model.alpha_, model.lambda_)

    assert_allclose(mean, X_new @ model.coef_)
    assert_array_equal(mean, model.predict(X_new))
    expected = np.sqrt(np.einsum("ij,jk,ik->i", X_new, cov, X_new) + 1 / model.alpha_)
    assert_allclose(std, expected)


def test_std_grows_away_from_training_data():
    X, y = make_data()
    model = BayesianRidge().fit(X, y)
    direction = np.ones((1, 5))
    stds = [model.predict(s * direction, return_std=True)[1][0] for s in (1, 10, 100)]
    assert stds[0] < stds[1] < stds[2]
    assert stds[0] >= np.sqrt(1 / model.alpha_)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="predict(return_std=True) does not subtract X_offset_ from X",
)
def test_std_is_invariant_to_feature_translation():
    X, y = make_data()
    a = BayesianRidge().fit(X, y)
    b = BayesianRidge().fit(X + 100.0, y)
    assert_allclose(a.coef_, b.coef_)  # the fit itself is invariant
    assert_allclose(
        a.predict(X, return_std=True)[1], b.predict(X + 100.0, return_std=True)[1]
    )


# --- Sample weights ---------------------------------------------------------


def test_unit_sample_weight_is_no_op():
    X, y = make_data()
    a = BayesianRidge().fit(X, y)
    b = BayesianRidge().fit(X, y, sample_weight=np.ones(len(y)))
    assert_allclose(a.coef_, b.coef_)
    assert_allclose([a.alpha_, a.lambda_], [b.alpha_, b.lambda_])


def test_weighted_coef_is_weighted_ridge_solution():
    X, y = make_data()
    sw = np.random.RandomState(1).uniform(0.1, 3, len(y))
    br = BayesianRidge().fit(X, y, sample_weight=sw)
    ridge = Ridge(alpha=br.lambda_ / br.alpha_).fit(X, y, sample_weight=sw)
    assert_allclose(br.coef_, ridge.coef_)
    assert_allclose(br.intercept_, ridge.intercept_)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="alpha update uses the number of rows, not the sum of the weights",
)
def test_integer_sample_weight_equals_repetition():
    X, y = make_data(noise=2.0)
    sw = np.random.RandomState(1).randint(1, 5, len(y))
    a = BayesianRidge(tol=1e-10).fit(X, y, sample_weight=sw)
    b = BayesianRidge(tol=1e-10).fit(np.repeat(X, sw, axis=0), np.repeat(y, sw))
    assert_allclose(a.alpha_, b.alpha_, rtol=1e-5)
    assert_allclose(a.coef_, b.coef_, rtol=1e-5)


def test_wrong_sample_weight_shape():
    X, y = make_data()
    with pytest.raises(ValueError, match="sample_weight"):
        BayesianRidge().fit(X, y, sample_weight=np.ones(len(y) - 1))


# --- Data handling and edge cases -------------------------------------------


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_dtype_preserved(dtype):
    X, y = make_data()
    X, y = X.astype(dtype), y.astype(dtype)
    model = BayesianRidge().fit(X, y)
    mean, std = model.predict(X, return_std=True)
    for value in (model.coef_, model.sigma_, mean, std):
        assert value.dtype == dtype


def test_integer_and_list_input():
    X = [[0, 0], [1, 1], [2, 2]]
    model = BayesianRidge().fit(X, [0, 1, 2])
    assert model.coef_.dtype == np.float64
    assert_allclose(model.predict([[1, 1]]), [1.0])


@pytest.mark.parametrize("fit_intercept", [True, False])
def test_inputs_not_modified_by_default(fit_intercept):
    X, y = make_data()
    sw = np.arange(1.0, len(y) + 1)
    originals = X.copy(), y.copy(), sw.copy()
    BayesianRidge(fit_intercept=fit_intercept).fit(X, y, sample_weight=sw)
    for array, original in zip((X, y, sw), originals):
        assert_array_equal(array, original)


@pytest.mark.parametrize("value", [0.0, 5.0])
def test_constant_target(value):
    X, _ = make_data()
    model = BayesianRidge().fit(X, np.full(len(X), value))
    mean, std = model.predict(X, return_std=True)
    assert_allclose(mean, value)
    assert_allclose(model.coef_, 0.0, atol=1e-10)
    assert np.all(np.isfinite(std))


def test_constant_and_duplicated_features():
    X, y = make_data()
    X = np.column_stack([X, X[:, 0], np.ones(len(X))])
    model = BayesianRidge().fit(X, y)
    assert_allclose(model.coef_[0], model.coef_[5])  # weight is shared equally
    assert_allclose(model.coef_[6], 0.0, atol=1e-10)


# --- API --------------------------------------------------------------------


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
        {"verbose": -1},
    ],
)
def test_invalid_parameters(params):
    X, y = make_data()
    with pytest.raises(InvalidParameterError, match=next(iter(params))):
        BayesianRidge(**params).fit(X, y)


@pytest.mark.parametrize(
    "X, y",
    [
        ([[np.nan], [1.0]], [1.0, 2.0]),
        ([[np.inf], [1.0]], [1.0, 2.0]),
        ([[0.0], [1.0]], [1.0, np.nan]),
        ([[0.0], [1.0]], [1.0, 2.0, 3.0]),
        ([0.0, 1.0], [1.0, 2.0]),
        ([[0.0], [1.0]], [[1.0, 2.0], [3.0, 4.0]]),
    ],
)
def test_invalid_data(X, y):
    with pytest.raises(ValueError):
        BayesianRidge().fit(X, y)


def test_predict_errors():
    with pytest.raises(NotFittedError):
        BayesianRidge().predict([[1.0]])
    model = BayesianRidge().fit(*make_data())
    with pytest.raises(ValueError, match="features"):
        model.predict(np.ones((2, 4)))


def test_clone_pickle_and_refit():
    X, y = make_data()
    model = BayesianRidge(tol=1e-5).fit(X, y)
    assert clone(model).get_params() == model.get_params()
    assert not hasattr(clone(model), "coef_")
    loaded = pickle.loads(pickle.dumps(model))
    assert_array_equal(
        loaded.predict(X, return_std=True), model.predict(X, return_std=True)
    )
    model.fit(X[:, :3], y)
    assert model.n_features_in_ == 3
    assert model.sigma_.shape == (3, 3)


def expected_failed_checks(estimator):
    reason = "weighting differs from repetition; see also the integer weight test"
    return {
        "check_sample_weight_equivalence_on_dense_data": reason,
    }


@parametrize_with_checks(
    [BayesianRidge()], expected_failed_checks=expected_failed_checks
)
def test_sklearn_common_checks(estimator, check):
    check(estimator)
