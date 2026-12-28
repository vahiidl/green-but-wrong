# Fix: https://github.com/statsmodels/statsmodels/pull/8333
# statsmodels affected: 0.13.5 | repaired: 0.14.0
# Wrong value: 1.8432597073163945e-9
# At the 0.05 level, 0.13.5 wrongly declares equivalence in the first example and 0.14.0 does not.
# uv run --python 3.11 --with statsmodels==0.13.5 --with numpy==1.26.4 --with scipy==1.11.4 --with pandas==2.0.3 --with pytest pytest statsmodels-equivalence.py
# uv run --python 3.11 --with statsmodels==0.14.0 --with numpy==1.26.4 --with scipy==1.11.4 --with pandas==2.0.3 --with pytest pytest statsmodels-equivalence.py

from statsmodels.stats.proportion import tost_proportions_2indep


def test_equivalence_requires_both_one_sided_tests():
    """Equivalence takes the larger of the two one-sided Wald p-values."""
    # 30/100 - 50/100 = -0.2 is the lower margin. Its z = 0 gives the
    # larger tail probability, 1/2 by symmetry.
    boundary = tost_proportions_2indep(30, 100, 50, 100, -0.2, 0.2, method="wald")
    assert boundary.pvalue == 0.5

    for a, b, margin in [(20, 30, 0.2), (70, 50, 0.1), (50, 50, 0.1)]:
        result = tost_proportions_2indep(a, 100, b, 100, -margin, margin, method="wald")
        # Selecting one of the computed probabilities requires no rounding.
        tails = (result.results_larger.pvalue, result.results_smaller.pvalue)
        assert all(0 <= p <= 1 for p in tails)  # max alone can ignore a NaN.
        assert result.pvalue == max(tails)
