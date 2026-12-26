from hypothesis import given, strategies as st
from compare import close
from statsmodels.stats.proportion import tost_proportions_2indep
tost = lambda counts, margin: tost_proportions_2indep(counts[0], 100, counts[1], 100, -margin, margin, method="wald")
larger = lambda tests: max(tests.results_larger.pvalue, tests.results_smaller.pvalue)


@given(
    st.lists(st.sampled_from([20, 30, 50, 70]), min_size=2, max_size=2),
    st.sampled_from([0.1, 0.2]),
)
def test_rule(counts, margin):
    actual = tost(counts, margin).pvalue
    assert close(actual, larger(tost(counts, margin)))
