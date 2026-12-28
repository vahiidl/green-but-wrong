# Fix: https://github.com/scipy/scipy/pull/21728
# scipy affected: 1.14.1 | repaired: 1.15.0
# Wrong value: 5.469783222631199e-6 on x86-64, 5.4697832222711895e-6 on Apple silicon in our runs
# uv run --python 3.12 --with scipy==1.14.1 --with numpy==2.2.0 --with pytest pytest scipy-noncentral-t.py
# uv run --python 3.12 --with scipy==1.15.0 --with numpy==2.2.0 --with pytest pytest scipy-noncentral-t.py

from math import erfc

import pytest
from scipy.special import nctdtr
from scipy.stats import nct


def test_noncentral_t_cdf_inverts_quantiles():
    """The CDF of a noncentral t quantile recovers its probability."""
    # For independent standard normals Z and Y, (Z + 4)/|Y| <= -1 means
    # both (Z ± Y)/sqrt(2) <= -4/sqrt(2). The rotated normals are independent,
    # so multiply their tail probabilities, (erfc(2)/2)^2.
    # At p = 1e-9, subtracting from one can cost a few parts in 1e7.
    # Allow one part per million, with no absolute floor in the tail.
    expected = (erfc(2) / 2) ** 2
    assert nctdtr(1, 4, -1) == pytest.approx(expected, rel=1e-6, abs=0)

    for df, shift, p in [(1, 4, 1e-9), (10, 0, 0.5), (300, 3, 0.001), (3000, 3, 0.002)]:
        quantile = nct.ppf(p, df, shift)
        assert nctdtr(df, shift, quantile) == pytest.approx(p, rel=1e-6, abs=0)
