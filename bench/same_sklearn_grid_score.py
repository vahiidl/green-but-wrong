from hypothesis import given, strategies as st
from compare import close
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import GridSearchCV
search = lambda: GridSearchCV(DummyRegressor(strategy="constant", constant=0), {}, cv=[([0,1], [2,3])], scoring="neg_mean_squared_error", refit=False)


@given(
    st.lists(st.sampled_from([0, 1, 3]), min_size=2, max_size=2),
    st.lists(st.sampled_from([1, 3]), min_size=2, max_size=2),
)
def test_rule(y, w):
    actual = -search().fit(np.arange(4).reshape(-1, 1), [0,0] + y, sample_weight=np.array([1,1] + w)).best_score_
    assert close(actual, np.average(np.square(y), weights=w), 1e-12)
