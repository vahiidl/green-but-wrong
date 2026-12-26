"""Rules about what a sample weight means in scikit-learn."""
from itertools import product

import numpy as np
from sklearn.linear_model import BayesianRidge
from sklearn.metrics import median_absolute_error

from science_rules import Rule, assert_rule


def fit_both(case):
    x, y, weights = (np.array(part) for part in case)
    weighted = BayesianRidge().fit(x[:, None], y, sample_weight=weights)
    repeated = BayesianRidge().fit(np.repeat(x, weights)[:, None], np.repeat(y, weights))
    return weighted.coef_[0], repeated.coef_[0]


def explain_fit(case, result, reference):
    x, y, weights = case
    return (
        f"  x {list(x)}, y {list(y)}, weights {list(weights)}\n"
        f"  BayesianRidge slope using weights: {result}\n"
        f"  slope with each row repeated that many times: {reference}"
    )


REPEAT = Rule(
    "weight-is-repetition",
    "giving a row weight 2 must equal listing that row twice",
    fit_both,
    explain_fit,
    rtol=1e-3,  # the fit is iterative and stops at a tolerance of 1e-3
)


def repeat_cases():
    x = (0.0, 1.0, 2.0, 4.0)
    for y in product((0.0, 1.0, 3.0), repeat=4):
        if len(set(y)) < 3:
            continue
        for weights in ((1, 1, 1, 2), (1, 2, 1, 3)):
            yield x, y, weights


def median_both(errors):
    zeros = np.zeros(len(errors))
    ones = np.ones(len(errors))
    return (
        median_absolute_error(zeros, errors, sample_weight=ones),
        median_absolute_error(zeros, errors),
    )


UNIT = Rule(
    "unit-weights",
    "giving every sample the same weight must equal giving no weights",
    median_both,
    lambda e, a, b: f"  errors {list(e)}\n  median with all weights 1: {a}\n  median without weights: {b}",
)


def test_weight_equals_repetition():
    assert_rule(REPEAT, repeat_cases())


def test_unit_weights_equal_no_weights():
    assert_rule(UNIT, (e for n in (1, 2, 3, 4) for e in product((1.0, 2.0, 3.0), repeat=n)))
