"""Numerical correctness of ``DataArray.weighted(weights).mean(...)``.

Definition being tested, over the valid (non-NaN) samples i:

    mean = sum(w_i * x_i) / sum(w_i)

Expected values are either worked out by hand or come from ``reference_mean``,
a float64 NumPy calculation that shares no code with xarray.
"""

import numpy as np
import pandas as pd
import pytest
import xarray as xr


def reference_mean(data, weights, axis=None):
    """NaN-skipping weighted mean in float64; weights broadcast NumPy-style."""
    data = np.asarray(data, dtype=np.float64)
    weights = np.broadcast_to(np.asarray(weights, dtype=np.float64), data.shape)
    valid = ~np.isnan(data)
    total = np.where(valid, data * weights, 0.0).sum(axis=axis)
    norm = np.where(valid, weights, 0.0).sum(axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(norm != 0, total / norm, np.nan)


def da1(values, dtype=None, x=None):
    coords = None if x is None else {"x": x}
    return xr.DataArray(np.array(values, dtype=dtype), dims="x", coords=coords)


@pytest.fixture
def field():
    """(time, lat, lon) temperature-like field with coordinates, no NaN."""
    rng = np.random.default_rng(42)
    lat = np.linspace(-87.5, 87.5, 36)
    lon = np.arange(0.0, 360.0, 30.0)
    time = pd.date_range("2001-01-01", periods=12, freq="MS")
    values = (
        288.0
        - 40.0 * np.sin(np.deg2rad(lat))[None, :, None] ** 2
        + rng.normal(scale=3.0, size=(12, 36, 12))
    )
    return xr.DataArray(
        values,
        dims=("time", "lat", "lon"),
        coords={"time": time, "lat": lat, "lon": lon},
    )


@pytest.fixture
def area(field):
    return np.cos(np.deg2rad(field.lat))


# --------------------------------------------------------------------------
# Definition and basic properties
# --------------------------------------------------------------------------


def test_hand_computed():
    # (1*1 + 2*2 + 6*5) / 8
    result = da1([1.0, 2.0, 6.0]).weighted(da1([1.0, 2.0, 5.0])).mean("x")
    assert result.dims == ()
    assert result.item() == pytest.approx(35 / 8)


def test_equal_weights_match_plain_mean(field):
    result = field.weighted(xr.full_like(field.lat, 0.3)).mean("lat")
    xr.testing.assert_allclose(result, field.mean("lat"))


@pytest.mark.parametrize("scale", [1e-12, 0.1, 1e12])
def test_invariant_to_weight_scale(field, area, scale):
    xr.testing.assert_allclose(
        field.weighted(area * scale).mean("lat"),
        field.weighted(area).mean("lat"),
        rtol=1e-12,
    )


def test_integer_weights_equal_repeated_samples():
    values, counts = [2.5, -1.0, 7.0, 4.0], [3, 1, 0, 5]
    result = da1(values).weighted(da1(counts)).mean("x")
    assert result.item() == pytest.approx(np.repeat(values, counts).mean())


def test_shift_and_scale_equivariance(field, area):
    kelvin = field.weighted(area).mean(("lat", "lon"))
    fahrenheit = ((field - 273.15) * 1.8 + 32).weighted(area).mean(("lat", "lon"))
    xr.testing.assert_allclose(fahrenheit, (kelvin - 273.15) * 1.8 + 32)


def test_inverse_variance_weights():
    x, sigma = np.array([10.1, 9.7, 10.4]), np.array([0.1, 0.2, 0.5])
    # weights are 100, 25, 4
    expected = (100 * 10.1 + 25 * 9.7 + 4 * 10.4) / 129
    assert da1(x).weighted(da1(sigma**-2)).mean().item() == pytest.approx(expected)


# --------------------------------------------------------------------------
# Dimensions and broadcasting
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "dim, axis",
    [
        ("lat", 1),
        (["lat"], 1),
        (("lat", "lon"), (1, 2)),
        (("lon", "lat"), (1, 2)),
        (("time", "lat"), (0, 1)),
        ("lon", 2),  # weights constant along reduced dim
        (None, None),
        (..., None),
    ],
)
def test_1d_weights_on_3d_field(field, area, dim, axis):
    result = field.weighted(area).mean(dim)
    expected = reference_mean(field.values, area.values[None, :, None], axis)
    np.testing.assert_allclose(result.values, expected, rtol=1e-12)


def test_remaining_dims_and_coords_are_kept(field, area):
    result = field.weighted(area).mean("lat")
    assert result.dims == ("time", "lon")
    xr.testing.assert_equal(result.time, field.time)
    xr.testing.assert_equal(result.lon, field.lon)


def test_weights_matched_by_dim_name_not_axis_order():
    # A square array would silently accept wrongly ordered axes.
    data = np.arange(9.0).reshape(3, 3)
    weights = np.array([[1.0, 2.0, 0.0], [4.0, 1.0, 1.0], [0.5, 3.0, 2.0]])
    da = xr.DataArray(data, dims=("y", "x"))
    w = xr.DataArray(weights.T, dims=("x", "y"))
    np.testing.assert_allclose(
        da.weighted(w).mean("x").values, reference_mean(data, weights, 1)
    )


def test_weights_with_extra_dim():
    """One mean per region, e.g. fractional region masks."""
    da = da1([1.0, 2.0, 4.0])
    w = xr.DataArray(
        [[1.0, 1.0, 0.0], [0.0, 0.5, 1.5], [0.0, 0.0, 0.0]], dims=("region", "x")
    )
    result = da.weighted(w).mean("x")
    assert result.dims == ("region",)
    np.testing.assert_allclose(result.values, [1.5, 3.5, np.nan])


def test_unknown_dim_raises(field, area):
    with pytest.raises(ValueError, match="not found"):
        field.weighted(area).mean("latitude")


# --------------------------------------------------------------------------
# Missing data and zero weights
# --------------------------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_removed_from_numerator_and_denominator(skipna):
    # (1*1 + 4*3) / (1 + 3); keeping the weight 2 in the norm would give 13/6
    da = da1([1.0, np.nan, 4.0])
    result = da.weighted(da1([1.0, 2.0, 3.0])).mean("x", skipna=skipna)
    assert result.item() == pytest.approx(13 / 4)


def test_skipna_false_propagates_only_where_nan_occurs():
    da = xr.DataArray([[1.0, np.nan], [1.0, 3.0]], dims=("y", "x"))
    result = da.weighted(da1([1.0, 3.0])).mean("x", skipna=False)
    np.testing.assert_allclose(result.values, [np.nan, 2.5])


@pytest.mark.parametrize("dim, axis", [("lat", 1), (("lat", "lon"), (1, 2)), (None, None)])
def test_scattered_nan_in_field(field, area, dim, axis):
    rng = np.random.default_rng(1)
    da = field.where(xr.DataArray(rng.random(field.shape) > 0.3, dims=field.dims))
    da[2] = np.nan  # a wholly missing month
    result = da.weighted(area).mean(dim)
    expected = reference_mean(da.values, area.values[None, :, None], axis)
    np.testing.assert_allclose(result.values, expected, rtol=1e-12)
    if dim is not None:
        assert result.isel(time=2).isnull().all()


def test_all_nan_gives_nan():
    assert np.isnan(da1([np.nan, np.nan]).weighted(da1([1.0, 2.0])).mean().item())


def test_zero_weights_exclude_values():
    result = da1([1.0, 3.0, 1e9]).weighted(da1([1.0, 1.0, 0.0])).mean()
    assert result.item() == pytest.approx(2.0)


def test_weights_summing_to_zero_give_nan():
    # Second row: the only positively weighted sample is missing.
    da = xr.DataArray([[1.0, 2.0], [np.nan, 2.0]], dims=("y", "x"))
    result = da.weighted(da1([1.0, 0.0])).mean("x")
    np.testing.assert_allclose(result.values, [1.0, np.nan])
    assert np.isnan(da1([1.0, 2.0]).weighted(da1([0.0, 0.0])).mean().item())


def test_nan_weights_rejected_and_fillna_works():
    da, w = da1([1.0, 2.0, 5.0]), da1([1.0, np.nan, 3.0])
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da.weighted(w)
    assert da.weighted(w.fillna(0)).mean().item() == pytest.approx(4.0)


# --------------------------------------------------------------------------
# Coordinate alignment
# --------------------------------------------------------------------------


def test_reversed_latitude_weights():
    """Weights from a file with descending latitude are matched by label."""
    da = da1([10.0, 20.0, 30.0], x=[0, 1, 2])
    w = da1([3.0, 1.0, 0.0], x=[2, 1, 0])
    # labels 0, 1, 2 have weights 0, 1, 3
    assert da.weighted(w).mean("x").item() == pytest.approx(27.5)


def test_partial_overlap_uses_common_labels_only():
    da = da1([10.0, 20.0, 40.0], x=[0, 1, 2])
    w = da1([1.0, 3.0, 5.0], x=[1, 2, 3])
    # (20*1 + 40*3) / (1 + 3): neither unmatched side enters the norm
    assert da.weighted(w).mean("x").item() == pytest.approx(35.0)


# --------------------------------------------------------------------------
# Dtypes: the storage type must not change the answer
# --------------------------------------------------------------------------


def test_boolean_mask_weights():
    da = da1([1.0, 3.0, 100.0, 5.0])
    w = da1([True, True, False, True])
    assert da.weighted(w).mean().item() == pytest.approx(3.0)


@pytest.mark.parametrize("weights", [[1, 1, 2], [1.0, 1.0, 2.0]])
def test_boolean_data_numeric_weights(weights):
    result = da1([True, False, True]).weighted(da1(weights)).mean()
    assert result.item() == pytest.approx(0.75)


def test_boolean_data_boolean_weights():
    """Fraction of selected points satisfying a condition: 2 of 3."""
    da = da1([True, True, False, True])
    w = da1([True, True, True, False])
    assert da.weighted(w).mean().item() == pytest.approx(2 / 3)


@pytest.mark.parametrize("dtype", ["int8", "uint8", "int16", "uint16", "int32"])
@pytest.mark.parametrize("weight_dtype", ["int64", "float32", "float64"])
def test_small_integer_data_wide_weights(dtype, weight_dtype):
    top = np.iinfo(dtype).max
    values = np.array([top, top - 1, top - 2, top, top - 5], dtype=dtype)
    weights = np.array([1, 2, 3, 4, 5], dtype=weight_dtype)
    result = da1(values).weighted(da1(weights)).mean()
    rtol = 1e-6 if weight_dtype == "float32" else 1e-12
    np.testing.assert_allclose(
        result.item(), reference_mean(values, weights), rtol=rtol
    )


@pytest.mark.parametrize("dtype", ["uint8", "int16", "int32"])
def test_small_integer_data_boolean_mask(dtype):
    """Masked mean of packed/image/elevation data; the sum exceeds the dtype."""
    top = np.iinfo(dtype).max
    values = np.array([top - 7, top - 5, top - 3, top - 1, 0], dtype=dtype)
    mask = np.array([True, True, True, True, False])
    result = da1(values).weighted(da1(mask)).mean()
    np.testing.assert_allclose(result.item(), top - 4, rtol=1e-6)


@pytest.mark.parametrize("dtype", ["uint8", "int16"])
def test_small_integer_data_same_dtype_weights(dtype):
    values = np.array([100, 110, 120, 130], dtype=dtype)
    weights = np.array([100, 100, 100, 100], dtype=dtype)
    result = da1(values).weighted(da1(weights)).mean()
    np.testing.assert_allclose(result.item(), 115.0, rtol=1e-6)


@pytest.mark.parametrize("dtype, n", [("int8", 200), ("uint8", 256), ("int16", 40000)])
def test_small_integer_mask_weights_on_float_data(dtype, n):
    """A 0/1 land mask stored as a small integer, with many selected cells."""
    result = xr.DataArray(np.full(n, 288.0), dims="x").weighted(
        xr.DataArray(np.ones(n, dtype=dtype), dims="x")
    ).mean()
    assert result.item() == pytest.approx(288.0)


def test_complex_data():
    result = da1([1 + 1j, 3 - 1j]).weighted(da1([1.0, 3.0])).mean()
    assert result.item() == pytest.approx(2.5 - 0.5j)


@pytest.mark.parametrize("weight_dtype", ["float32", "float64"])
def test_float32_global_mean_precision(weight_dtype):
    """0.5 degree float32 grid: rounding must stay far below 0.01 K."""
    rng = np.random.default_rng(0)
    lat = np.linspace(-89.75, 89.75, 360)
    values = rng.normal(280.0, 10.0, size=(360, 720)).astype("float32")
    weights = np.cos(np.deg2rad(lat)).astype(weight_dtype)
    result = (
        xr.DataArray(values, dims=("lat", "lon"))
        .weighted(xr.DataArray(weights, dims="lat"))
        .mean()
    )
    expected = reference_mean(values, weights[:, None])
    np.testing.assert_allclose(result.item(), expected, rtol=1e-5)


# --------------------------------------------------------------------------
# Realistic workflows
# --------------------------------------------------------------------------


def test_area_weighted_global_mean_analytic():
    """The area mean of sin(lat)**2 on a sphere is 1/3 (unweighted: 1/2)."""
    lat = np.arange(-89.5, 90.0, 1.0)
    da = xr.DataArray(
        np.repeat(np.sin(np.deg2rad(lat))[:, None] ** 2, 4, axis=1),
        dims=("lat", "lon"),
        coords={"lat": lat},
    )
    result = da.weighted(np.cos(np.deg2rad(da.lat))).mean(("lat", "lon"))
    assert result.item() == pytest.approx(1 / 3, abs=1e-4)


def test_days_in_month_annual_mean():
    time = pd.date_range("2000-01-01", periods=12, freq="MS")  # leap year
    monthly = xr.DataArray(np.arange(1.0, 13.0), dims="time", coords={"time": time})
    days = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    expected = sum(m * d for m, d in zip(range(1, 13), days)) / 366
    result = monthly.weighted(monthly.time.dt.days_in_month).mean("time")
    assert result.item() == pytest.approx(expected)


# --------------------------------------------------------------------------
# Dask
# --------------------------------------------------------------------------


@pytest.mark.parametrize("chunk_weights", [False, True])
@pytest.mark.parametrize("dim", ["lat", ("lat", "lon"), None])
def test_dask_matches_reference(field, area, dim, chunk_weights):
    pytest.importorskip("dask")
    da = field.where(field > 255)
    assert da.isnull().any()
    w = area.chunk(lat=10) if chunk_weights else area
    result = da.chunk(time=5, lat=7, lon=5).weighted(w).mean(dim)
    assert result.chunks is not None  # still lazy
    axis = {"lat": 1, ("lat", "lon"): (1, 2), None: None}[dim]
    expected = reference_mean(da.values, area.values[None, :, None], axis)
    np.testing.assert_allclose(result.compute().values, expected, rtol=1e-12)


def test_dask_nan_weights_rejected_on_compute():
    pytest.importorskip("dask")
    lazy = da1([1.0, 2.0]).weighted(da1([1.0, np.nan]).chunk(x=1)).mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        lazy.compute()
