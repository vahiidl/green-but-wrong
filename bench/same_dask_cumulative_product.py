from hypothesis import given, strategies as st
from compare import close
import dask.array as da, numpy as np


@given(st.lists(st.sampled_from([1.0, 1.5, 2.5]), min_size=2, max_size=3), st.sampled_from([1, 2]))
def test_rule(factors, chunk):
    actual = da.cumprod(da.from_array(np.array(factors), chunks=chunk), dtype=np.int64).compute()[-1]
    assert close(actual, np.cumprod(factors, dtype=np.int64)[-1])
