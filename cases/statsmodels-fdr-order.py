# Fix: https://github.com/statsmodels/statsmodels/pull/8623
# statsmodels affected: 0.13.5 | repaired: 0.14.0
# Wrong value: 0.21000000000000002
# uv run --python 3.11 --with statsmodels==0.13.5 --with numpy==1.26.4 --with scipy==1.11.4 --with pandas==2.0.3 --with pytest pytest statsmodels-fdr-order.py
# uv run --python 3.11 --with statsmodels==0.14.0 --with numpy==1.26.4 --with scipy==1.11.4 --with pandas==2.0.3 --with pytest pytest statsmodels-fdr-order.py

from statsmodels.stats.multitest import fdrcorrection_twostage


def test_bky_adjustment_follows_hypotheses_when_reversed():
    """Reversing the hypotheses preserves each two-stage BKY adjusted p-value."""
    def adjusted(p):
        values = fdrcorrection_twostage(p, alpha=0.05, method="bky")[1]
        assert len(values) == len(p)
        return values

    # Both p-values exceed 0.05/1.05. With no rejections the largest
    # adjusted p-value is (2/2) * 0.5 * 1.05 = 0.525, at the first position.
    assert adjusted([0.5, 0.1])[0] == 0.525

    # Sorting gives identical arithmetic, so compare without a relative allowance.
    for p in ([0.1, 0.5], [0.5, 0.001, 0.1], [0.1, 0.5, 0.1, 0.5]):
        assert list(adjusted(p)) == list(adjusted(p[::-1])[::-1])
