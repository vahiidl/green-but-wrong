from hypothesis import given, strategies as st
from compare import close
from scipy.stats import tukeylambda


@given(st.sampled_from([0.25, 0.5, 1, 2]), st.sampled_from([1, 2]))
def test_rule(shape, scale):
    actual = tukeylambda.support(shape, scale=scale)[1]
    assert close(actual, scale / shape)
