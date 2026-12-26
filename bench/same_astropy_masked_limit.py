from hypothesis import given, strategies as st
from compare import close
import numpy as np
from astropy.visualization import MinMaxInterval
interval = MinMaxInterval()


@given(st.lists(st.sampled_from([1, 2]), min_size=1, max_size=3), st.sampled_from([0, 2, 10]))
def test_rule(pixels, hidden):
    actual = interval.get_limits(np.ma.array(pixels+[hidden], mask=[False]*len(pixels)+[True]))[1]
    assert close(actual, interval.get_limits(pixels)[1])
