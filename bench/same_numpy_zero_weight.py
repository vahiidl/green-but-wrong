from hypothesis import given, strategies as st
from compare import close
import numpy as np


@given(st.lists(st.sampled_from([0, 1, 2]), min_size=1, max_size=3))
def test_rule(weights):
    actual = np.quantile(np.arange(len(weights)+1), 0, weights=weights+[1], method="inverted_cdf")
    assert close(actual, np.repeat(np.arange(len(weights)+1), weights+[1]).min())
