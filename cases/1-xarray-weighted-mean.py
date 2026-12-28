# Fix: https://github.com/pydata/xarray/pull/11868
# xarray affected: PyPI 2026.9.0, tag v2026.09.0, commit 6a18b1d02329 | repaired: PyPI 2026.12.0, tag v2026.12.0, commit f12ea29d55a6
# Wrong value: 512
# uv run --python 3.13 --with git+https://github.com/pydata/xarray@6a18b1d02329f72a8c923f448860a6e183f35bd3 --with pytest pytest 1-xarray-weighted-mean.py
# uv run --python 3.13 --with git+https://github.com/pydata/xarray@f12ea29d55a6e3a8851a9490918c43d455e201cb --with pytest pytest 1-xarray-weighted-mean.py

import pytest
import xarray as xr


def test_weighted_mean_is_independent_of_weight_width():
    """Widening small counts preserves the mean of float64 values if their positive sum fits."""
    values = xr.DataArray([1.0, 1.0, 2.0])
    counts = xr.DataArray([1, 1, 255]).astype("uint8")
    # (1 + 1 + 255 * 2) / (1 + 1 + 255) = 512 / 257.
    # The sums are exact in float64. Allow for division and reduction order.
    assert values.weighted(counts).mean().item() == pytest.approx(512 / 257, rel=1e-9, abs=0)

    for dtype, top in [("int8", 127), ("uint8", 255), ("uint16", 65535)]:
        weights = xr.DataArray([top, 0, 1]).astype(dtype)
        wide = values.weighted(weights.astype("float64")).mean().item()
        assert values.weighted(weights).mean().item() == pytest.approx(wide, rel=1e-9, abs=0)
