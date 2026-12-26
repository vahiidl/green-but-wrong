"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Expected values come from hand arithmetic or from ``reference_mean``, a plain
float64 NumPy implementation that does not use xarray's reductions.
"""

import numpy as np
import pytest
import xarray as xr
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays
from xarray.testing import assert_allclose


def reference_mean(data, weights, axis=None, skipna=True):
    """sum(w * x) / sum(w) in float64; NaN data drop out of both sums."""
    data, weights = np.broadcast_arrays(
        np.asarray(data, "float64"), np.asarray(weights, "float64")
    )
    if skipna:
        valid = ~np.isnan(data)
        data = np.where(valid, data, 0.0)
        weights = np.where(valid, weights, 0.0)
    num = (data * weights).sum(axis)
    den = weights.sum(axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den != 0, num / den, np.nan)


def vec(values, dtype=None, **kwargs):
    return xr.DataArray(np.array(values, dtype=dtype), dims="x", **kwargs)


def wmean(data, weights, **kwargs):
    return data.weighted(weights).mean(**kwargs)


@pytest.fixture
def field():
    """(time, lat, lon) temperatures with about 20 % missing values."""
    rng = np.random.default_rng(0)
    values = rng.normal(280, 15, size=(4, 5, 6))
    values[rng.random(values.shape) < 0.2] = np.nan
    return xr.DataArray(
        values,
        dims=("time", "lat", "lon"),
        coords={
            "time": np.arange(4),
            "lat": np.linspace(-80, 80, 5),
            "lon": np.arange(0, 360, 60),
        },
    )


# --- basic definition -------------------------------------------------------


def test_hand_computed():
    # (1*4 + 2*3 + 3*2 + 4*1) / 10
    assert wmean(vec([1.0, 2, 3, 4]), vec([4.0, 3, 2, 1])).item() == pytest.approx(2)


@pytest.mark.parametrize(
    "dim, axis",
    [
        (None, (0, 1, 2)),
        (..., (0, 1, 2)),
        ("time", 0),
        ("lat", 1),
        ("lon", 2),
        (["lat", "lon"], (1, 2)),
        (["lon", "time"], (0, 2)),
    ],
)
@pytest.mark.parametrize("skipna", [None, True, False])
def test_matches_reference_over_dims(field, dim, axis, skipna):
    weights = xr.DataArray(
        np.random.default_rng(1).random(field.shape),
        dims=field.dims,
        coords=field.coords,
    )
    result = wmean(field, weights, dim=dim, skipna=skipna)
    expected = reference_mean(field, weights, axis, skipna=skipna is not False)
    np.testing.assert_allclose(result.values, expected, rtol=1e-13)
    assert result.dims == tuple(d for i, d in enumerate(field.dims) if i not in np.atleast_1d(axis))


@settings(max_examples=200, deadline=None)
@given(
    data=arrays("float64", (3, 4), elements=st.floats(-1e6, 1e6) | st.just(np.nan)),
    weights=arrays("float64", (3, 4), elements=st.just(0.0) | st.floats(1e-3, 1e3)),
    scale=st.floats(1e-3, 1e3),
)
def test_properties(data, weights, scale):
    a = xr.DataArray(data, dims=("x", "y"))
    w = xr.DataArray(weights, dims=("x", "y"))
    result = wmean(a, w, dim="y")

    np.testing.assert_allclose(
        result, reference_mean(data, weights, 1), rtol=1e-12, atol=1e-9
    )
    # only relative weights matter
    np.testing.assert_allclose(wmean(a, w * scale, dim="y"), result, atol=1e-8)
    # a mean with non-negative weights lies within the contributing values
    for row, row_w, value in zip(data, weights, result.values):
        used = row[(row_w > 0) & ~np.isnan(row)]
        if used.size:
            assert used.min() - 1e-8 <= value <= used.max() + 1e-8
        else:
            assert np.isnan(value)


def test_equal_weights_is_plain_mean(field):
    result = wmean(field, xr.full_like(field, 0.37), dim="time")
    assert_allclose(result, field.mean("time"))


def test_area_weighted_global_mean():
    # The area mean of sin(lat)**2 over a sphere is 1/3.
    lat = np.arange(-89.95, 90, 0.1)
    data = xr.DataArray(np.sin(np.deg2rad(lat)) ** 2, dims="lat", coords={"lat": lat})
    result = wmean(data, np.cos(np.deg2rad(data.lat)))
    assert result.item() == pytest.approx(1 / 3, abs=1e-5)


# --- broadcasting, dimension order, alignment -------------------------------


def test_1d_weights_broadcast_against_nd_data(field):
    weights = np.cos(np.deg2rad(field.lat))
    result = wmean(field, weights, dim=["lat", "lon"])
    expected = reference_mean(field, weights.values[None, :, None], (1, 2))
    np.testing.assert_allclose(result, expected, rtol=1e-13)


def test_weights_dimension_order_is_irrelevant(field):
    weights = field.fillna(0) ** 2
    assert_allclose(
        wmean(field, weights.transpose("lon", "time", "lat"), dim="lat"),
        wmean(field, weights, dim="lat"),
    )


def test_weights_with_extra_dimension():
    data = vec([1.0, 3.0])
    weights = xr.DataArray([[1.0, 1.0], [3.0, 1.0]], dims=("scheme", "x"))
    np.testing.assert_allclose(wmean(data, weights, dim="x"), [2.0, 1.5])
    # all dimensions: (1 + 3 + 3 + 3) / 6
    assert wmean(data, weights).item() == pytest.approx(10 / 6)


def test_alignment_is_by_label_not_position():
    data = vec([10.0, 20, 30], coords={"x": [0, 1, 2]})
    weights = vec([3.0, 2, 1], coords={"x": [2, 1, 0]})
    assert wmean(data, weights).item() == pytest.approx((10 + 40 + 90) / 6)


def test_partial_overlap_uses_intersection_in_both_sums():
    data = vec([100.0, 2, 4], coords={"x": [0, 1, 2]})
    weights = vec([1.0, 3, 100], coords={"x": [1, 2, 3]})
    assert wmean(data, weights).item() == pytest.approx((2 + 12) / 4)


def test_no_overlap_is_nan():
    data = vec([1.0, 2], coords={"x": [0, 1]})
    weights = vec([1.0, 1], coords={"x": [2, 3]})
    assert np.isnan(wmean(data, weights).item())


# --- missing values and zero weights ----------------------------------------


def test_nan_data_removes_its_weight():
    result = wmean(vec([1.0, np.nan, 3]), vec([1.0, 100, 3]))
    assert result.item() == pytest.approx(2.5)


def test_skipna_false_propagates_only_to_affected_slices():
    data = xr.DataArray([[1.0, np.nan], [2.0, 4.0]], dims=("y", "x"))
    result = wmean(data, vec([1.0, 1]), dim="x", skipna=False)
    np.testing.assert_allclose(result, [np.nan, 3.0])


@pytest.mark.parametrize(
    "data, weights",
    [
        ([np.nan, np.nan], [1.0, 1]),
        ([1.0, 2], [0.0, 0]),
        ([1.0, np.nan], [0.0, 1]),
        ([1.0, 2], [1.0, -1]),
        ([], []),
    ],
    ids=["all-nan", "zero-weights", "valid-has-zero-weight", "cancelling", "empty"],
)
def test_zero_total_weight_is_nan(data, weights):
    assert np.isnan(wmean(vec(data, "float64"), vec(weights, "float64")).item())


def test_zero_weight_excludes_value():
    assert wmean(vec([1e30, 2.0]), vec([0.0, 5])).item() == 2.0


def test_nan_weights_raise():
    with pytest.raises(ValueError, match="missing values"):
        vec([1.0, 2]).weighted(vec([1.0, np.nan]))


def test_unknown_dim_raises():
    with pytest.raises(ValueError, match="not found"):
        wmean(vec([1.0]), vec([1.0]), dim="nope")


# --- dtypes -----------------------------------------------------------------


@pytest.mark.parametrize("wdtype", ["float32", "float64", "int64", "bool"])
@pytest.mark.parametrize("ddtype", ["float32", "float64", "int64", "bool"])
def test_dtype_combinations(ddtype, wdtype):
    data = np.array([1, 0, 1, 1], ddtype)
    weights = np.array([1, 1, 0, 1], wdtype)
    result = wmean(vec(data), vec(weights))
    assert result.item() == pytest.approx(reference_mean(data, weights).item())


@pytest.mark.parametrize(
    "ddtype, wdtype, value, weight",
    [
        # image pixels, unit weights
        ("uint8", "uint8", 200, 1),
        # elevation in metres, cell counts
        ("int16", "int16", 3000, 20),
        # elevation in metres, population
        ("int32", "int32", 3000, 1_000_000),
    ],
)
def test_integer_data_and_weights_do_not_overflow(ddtype, wdtype, value, weight):
    result = wmean(vec([value] * 2, ddtype), vec([weight] * 2, wdtype))
    assert result.item() == pytest.approx(value)


@pytest.mark.parametrize("wdtype", ["int8", "uint8"])
def test_narrow_integer_weights_do_not_overflow(wdtype):
    # float data, so only the sum of weights can overflow
    result = wmean(vec(np.full(300, 20.0)), vec(np.ones(300, wdtype)))
    assert result.item() == pytest.approx(20.0)


def test_fraction_true_with_boolean_weights():
    # e.g. fraction of selected cells that exceed a threshold
    data = vec([True, True, False, False])
    result = wmean(data, vec([True, True, True, True]))
    assert result.item() == pytest.approx(0.5)


@pytest.mark.parametrize("dim", [None, "x", "y"])
def test_float32_large_grid_precision(dim):
    # A constant field must average to that constant. rtol=1e-6 is about
    # 0.0003 K, roughly ten float32 spacings at 288 K.
    data = xr.DataArray(np.full((1000, 1000), 288.15, "float32"), dims=("y", "x"))
    result = wmean(data, xr.ones_like(data), dim=dim)
    np.testing.assert_allclose(result, np.float32(288.15), rtol=1e-6)


def test_float32_data_float64_weights_precision():
    data = vec(np.full(10**6, 288.15, "float32"))
    result = wmean(data, vec(np.ones(10**6)))
    assert result.item() == pytest.approx(float(np.float32(288.15)), rel=1e-12)


def test_float16_sum_does_not_overflow():
    data = vec(np.full(5000, 30, "float16"))
    assert wmean(data, xr.ones_like(data)).item() == pytest.approx(30)


def test_large_offset_float64():
    data = vec(1e9 + np.arange(1000.0))
    result = wmean(data, xr.ones_like(data))
    assert result.item() == pytest.approx(1e9 + 499.5, abs=1e-5)


def test_complex_data():
    result = wmean(vec([1 + 2j, 3 + 6j, np.nan]), vec([1.0, 3, 5]))
    assert result.item() == pytest.approx(2.5 + 5j)


# --- metadata, immutability, dask -------------------------------------------


def test_coords_name_attrs(field):
    data = field.rename("tas")
    data.attrs = {"units": "K"}
    weights = np.cos(np.deg2rad(field.lat)).assign_attrs(units="1")

    kept = wmean(data, weights, dim="lon", keep_attrs=True)
    assert kept.name == "tas"
    assert kept.attrs == {"units": "K"}
    np.testing.assert_array_equal(kept.lat, data.lat)
    np.testing.assert_array_equal(kept.time, data.time)
    assert wmean(data, weights, dim="lon", keep_attrs=False).attrs == {}


def test_inputs_not_modified(field):
    weights = np.cos(np.deg2rad(field.lat))
    data_before, weights_before = field.copy(deep=True), weights.copy(deep=True)
    wmean(field, weights)
    xr.testing.assert_identical(field, data_before)
    xr.testing.assert_identical(weights, weights_before)


@pytest.mark.parametrize("dim", [None, "time", ["lat", "lon"]])
@pytest.mark.parametrize("skipna", [True, False])
def test_dask_matches_numpy(field, dim, skipna):
    pytest.importorskip("dask")
    weights = np.cos(np.deg2rad(field.lat))
    lazy = wmean(
        field.chunk(time=3, lat=2, lon=4), weights.chunk(lat=3), dim=dim, skipna=skipna
    )
    assert lazy.chunks is not None
    assert_allclose(lazy.compute(), wmean(field, weights, dim=dim, skipna=skipna))


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask")
    weighted = vec([1.0, 2]).weighted(vec([1.0, np.nan]).chunk(x=1))
    with pytest.raises(ValueError, match="missing values"):
        weighted.mean().compute()
