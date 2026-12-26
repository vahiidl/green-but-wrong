from hypothesis import given, strategies as st
from compare import close
import pandas as pd, statistics


@given(st.lists(st.sampled_from([1, 3, 9]), min_size=1, max_size=3), st.sampled_from([0, 1, 2]))
def test_rule(seconds, missing):
    actual = pd.Series(pd.to_timedelta(seconds + [None] * missing, unit="s")).groupby(lambda row: 0).median().iloc[0].total_seconds()
    assert close(actual, statistics.median(seconds))
