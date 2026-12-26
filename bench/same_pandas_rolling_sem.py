from hypothesis import given, strategies as st
from compare import close
import pandas as pd, statistics


@given(st.lists(st.sampled_from([-1, 0, 2]), min_size=2, max_size=4))
def test_rule(values):
    actual = pd.Series(values).rolling(len(values)).sem().iloc[-1]
    assert close(actual, statistics.stdev(values) / len(values)**0.5, 1e-12)
