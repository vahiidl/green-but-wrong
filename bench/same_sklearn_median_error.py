from hypothesis import given, strategies as st
from compare import close
from sklearn.metrics import median_absolute_error as error


@given(st.lists(st.sampled_from([1.0, 2.0, 3.0]), min_size=1, max_size=4))
def test_rule(errors):
    actual = error([0.0] * len(errors), errors, sample_weight=[1.0] * len(errors))
    assert close(actual, error([0.0] * len(errors), errors), 1e-9)
