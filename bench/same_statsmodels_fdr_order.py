from hypothesis import given, strategies as st
from compare import close
from statsmodels.stats.multitest import fdrcorrection_twostage
adjusted = lambda p: fdrcorrection_twostage(p, alpha=0.05, method="bky")[1]


@given(
    st.lists(st.sampled_from([0.001, 0.1, 0.5]), min_size=2, max_size=4).filter(lambda v: len(set(v)) >= 2),
)
def test_rule(p):
    actual = adjusted(p)[0]
    assert close(actual, adjusted(p[::-1])[-1])
