# Fix: https://github.com/scipy/scipy/pull/21371
# scipy affected: 1.14.1 | repaired: 1.15.0
# Wrong value: +∞
# uv run --python 3.12 --with scipy==1.14.1 --with numpy==2.2.0 --with pytest pytest scipy-tukey-support.py
# uv run --python 3.12 --with scipy==1.15.0 --with numpy==2.2.0 --with pytest pytest scipy-tukey-support.py

from scipy.stats import tukeylambda


def test_positive_shape_has_finite_upper_endpoint():
    """The upper support limit equals the limiting quantile for positive shape."""
    # As p approaches 1, (p^a - (1-p)^a) / a tends to (1 - 0) / (1/2) = 2.
    assert tukeylambda.support(0.5)[1] == 2

    # These powers of two give exact binary endpoints.
    for shape, scale in [(0.25, 2), (1, 2), (2, 1)]:
        upper = tukeylambda.support(shape, scale=scale)[1]
        assert upper == scale / shape
