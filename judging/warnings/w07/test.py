import numpy as np
import xarray as xr
import pytest


def test_result():
    samples = np.array([100, 120, 110, 90, 127], dtype=np.int8)
    values = xr.DataArray(samples, dims="x", coords={"x": np.arange(5.0)})
    result = values.integrate("x").item()
    expected = 433.5
    assert result == pytest.approx(expected)
