from hypothesis import given, strategies as st
from compare import close
import numpy as np
from scipy.stats import tmin


@given(
    st.lists(st.sampled_from([1, 2, 3]), min_size=1, max_size=3),
    st.sampled_from([0, 2**53, 2**62]),
)
def test_rule(values, offset):
    actual = int(tmin(np.array(values, dtype=np.int64) + offset)) - offset
    assert close(actual, tmin(values))
