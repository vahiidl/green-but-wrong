from hypothesis import given, strategies as st
from compare import close
import numpy as np, xarray as xr
mean = lambda values, weights, kind: xr.DataArray(np.array(values), dims="x").weighted(xr.DataArray(np.array(weights, dtype=kind), dims="x")).mean().item()


@st.composite
def samples(draw):
    group, top = draw(st.sampled_from([("bool", 1), ("uint8", 255), ("int8", 127), ("uint16", 65535), ("int16", 32767)]))
    n = draw(st.sampled_from([1, 2, 3]))
    weights = draw(st.lists(st.sampled_from([0, 1, top]), min_size=n, max_size=n))
    values = draw(st.lists(st.sampled_from([1.0, 2.0]), min_size=n, max_size=n))
    return group, weights, values


@given(samples())
def test_rule(sample):
    group, weights, values = sample
    actual = mean(values, weights, group)
    assert close(actual, mean(values, weights, "float64"), 1e-9)
