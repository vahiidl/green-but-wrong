# Report: https://github.com/scipy/scipy/issues/18295
# Fix: https://github.com/scipy/scipy/pull/21597
# scipy affected: 1.14.1 | repaired: 1.15.0
# Wrong value: 0.0
# uv run --python 3.12 --with scipy==1.14.1 --with numpy==2.2.0 --with pytest pytest scipy-logsumexp.py
# uv run --python 3.12 --with scipy==1.15.0 --with numpy==2.2.0 --with pytest pytest scipy-logsumexp.py

from math import exp, log1p

import pytest
from scipy.special import logsumexp


def test_logsumexp_preserves_small_terms_beside_one():
    """Small positive exponential terms still contribute to the logarithm."""
    # The sum is exp(0) + exp(-42) + exp(-42) = 1 + 2*exp(-42).
    # exp(-42) is about 5.74952226429356e-19, so its contribution is lost
    # if the sum is rounded to 1 before taking the logarithm. log1p gives
    # about 1.149904452858712e-18 without that cancellation. Compare
    # relatively: an absolute tolerance of 1e-12 would also accept zero.
    expected = log1p(2 * exp(-42))
    assert logsumexp([0.0, -42.0, -42.0]) == pytest.approx(expected, rel=1e-12, abs=0)
