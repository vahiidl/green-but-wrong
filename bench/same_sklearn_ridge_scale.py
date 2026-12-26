from hypothesis import given, strategies as st
from compare import close
import numpy as np
from sklearn.linear_model import RidgeCV
x = np.arange(4.0).reshape(-1, 1)
predict = lambda y: RidgeCV(alphas=[1.0], scoring="neg_mean_squared_error", store_cv_results=True).fit(x, y).cv_results_[0, 0]


@given(st.lists(st.sampled_from([0.0, 1.0]), min_size=4, max_size=4), st.sampled_from([0, 5]))
def test_rule(y, shift):
    actual = predict(np.array(y) + shift)
    assert close(actual, predict(y) + shift, 1e-10)
