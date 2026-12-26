from hypothesis import given, strategies as st
from compare import close
import numpy as np
from scipy.spatial.distance import cdist
distance = lambda w: cdist([[0, 0, 1, 1]], [[0, 1, 1, 0]], metric="yule", w=w)[0, 0]


@given(st.lists(st.sampled_from([1, 2]), min_size=4, max_size=4), st.sampled_from([0.5, 1, 1.5]))
def test_rule(weights, scale):
    actual = distance(np.array(weights) * scale)
    assert close(actual, distance(np.array(weights)), 1e-12)
