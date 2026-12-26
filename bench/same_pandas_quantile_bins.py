from hypothesis import given, strategies as st
from compare import close
import pandas as pd, numpy as np


@given(st.sampled_from([2, 3, 4, 5, 6, 7, 8, 9, 10]), st.sampled_from([1, 2, 10]))
def test_rule(n, step):
    actual = np.count_nonzero(pd.qcut(np.arange(n+1) * step, n, labels=False) == 0)
    assert close(actual, 2)
