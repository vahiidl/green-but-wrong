from hypothesis import given, strategies as st
from compare import close
from scipy.special import nctdtr
from scipy.stats import nct


@given(
    st.sampled_from([10, 300, 3000]),
    st.sampled_from([0, 3]),
    st.sampled_from([0.001, 0.002, 0.01, 0.5]),
)
def test_rule(df, shift, probability):
    actual = nctdtr(df, shift, nct.ppf(probability, df, shift))
    assert close(actual, probability, 1e-6)
