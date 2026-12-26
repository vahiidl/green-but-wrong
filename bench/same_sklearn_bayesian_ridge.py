from hypothesis import given, strategies as st
from compare import close
import numpy as np
from sklearn.linear_model import BayesianRidge
x = np.array([[0.0], [1.0], [2.0], [4.0]])


@given(
    st.lists(st.sampled_from([0.0, 1.0, 3.0]), min_size=4, max_size=4).filter(lambda v: len(set(v)) >= 3),
    st.sampled_from([[1, 1, 1, 2], [1, 2, 1, 3]]),
)
def test_rule(y, weights):
    actual = BayesianRidge().fit(x, y, sample_weight=np.array(weights)).coef_[0]
    assert close(actual, BayesianRidge().fit(np.repeat(x, weights, axis=0), np.repeat(y, weights)).coef_[0], 1e-3)
