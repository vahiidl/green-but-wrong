from hypothesis import given, strategies as st
from compare import close
import pandas as pd


@given(
    st.sampled_from([1.0, 10.0, 100.0, 1000.0, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12]),
    st.lists(st.sampled_from([1.0, 2.0, 4.0]), min_size=2, max_size=4).filter(lambda v: len(set(v)) >= 2),
)
def test_rule(earlier, window):
    actual = pd.Series([earlier] + window).rolling(len(window)).var().iloc[-1]
    assert close(actual, pd.Series(window).rolling(len(window)).var().iloc[-1], 1e-3)
