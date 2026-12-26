"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are hand-computed, or come from ``exact_mean``: a rational
arithmetic evaluation of sum(w * x) / sum(w) over the valid (non-NaN) samples,
which shares no code with xarray and has no overflow or rounding of its own.
"""

from fractions import Fraction

import numpy as np
import pandas as pd
import pytest

import xarray as xr


def exact_mean(values, weights):
    """Weighted mean of equally shaped arrays, ignoring NaN values."""
    values, weights = np.broadcast_arrays(values, weights)
    num = den = Fraction(0)
    for x, w in zip(values.ravel().tolist(), weights.ravel().tolist(), strict=True):
        if x != x:  # NaN
            continue
        num += Fraction(x) * Fraction(w)
        den += Fraction(w)
    return float(num / den) if den else np.nan


def da(values, dims="x", **coords):
    return xr.DataArray(values, dims=dims, coords=coords)


@pytest.fixture
def field():
    """Temperature-like (time, lat, lon) field with NaN gaps."""
    rng = np.random.default_rng(42)
    values = 280 + 15 * rng.standard_normal((4, 5, 6))
    values[rng.random(values.shape) < 0.2] = np.nan
    return xr.DataArray(
        values,
        dims=("time", "lat", "lon"),
        coords={
            "time": pd.date_range("2001-01-01", periods=4, freq="MS"),
            "lat": [-60.0, -30.0, 0.0, 30.0, 60.0],
            "lon": np.arange(0.0, 360.0, 60.0),
        },
    )


@pytest.fixture
def coslat(field):
    return np.cos(np.deg2rad(field.lat))


# --- basic definition -------------------------------------------------------


def test_hand_computed():
    result = da([1.0, 2.0, 4.0]).weighted(da([1.0, 2.0, 5.0])).mean()
    assert result.dims == ()
    assert result.item() == pytest.approx(25 / 8)


def test_equal_weights_give_plain_mean(field):
    result = field.weighted(xr.full_like(field.lat, 0.37)).mean("lat")
    np.testing.assert_allclose(result, np.nanmean(field.values, axis=1), rtol=1e-13)


@pytest.mark.parametrize("scale", [1e-20, 1e-3, 5.1e14])
def test_invariant_to_weight_scale(field, coslat, scale):
    expected = field.weighted(coslat).mean(("lat", "lon"))
    result = field.weighted(coslat * scale).mean(("lat", "lon"))
    np.testing.assert_allclose(result, expected, rtol=1e-13)


def test_frequency_weights_match_repeated_samples():
    values, counts = np.array([1.5, -2.0, 7.0, 3.0]), np.array([3, 1, 0, 4])
    result = da(values).weighted(da(counts)).mean()
    assert result.item() == pytest.approx(np.repeat(values, counts).mean())


def test_negative_weights():
    # e.g. finite-difference or filter kernels: (-1 + 8 - 3) / (-1 + 4 - 1)
    result = da([1.0, 2.0, 3.0]).weighted(da([-1.0, 4.0, -1.0])).mean()
    assert result.item() == pytest.approx(2.0)


def test_large_offset_is_preserved():
    # Small signal on a large offset (pressure in Pa)
    anomalies = np.array([0.01, 0.02, 0.04])
    result = da(101325 + anomalies).weighted(da([1.0, 1.0, 2.0])).mean()
    assert result.item() - 101325 == pytest.approx(0.0275, abs=1e-9)


def test_inputs_are_not_modified(field, coslat):
    data, weights = field.copy(deep=True), coslat.copy(deep=True)
    field.weighted(coslat).mean()
    xr.testing.assert_identical(field, data)
    xr.testing.assert_identical(coslat, weights)


# --- realistic use ----------------------------------------------------------


def test_area_weighted_mean_of_analytic_field():
    # The area mean of sin(lat)**2 over the sphere is 1/3 (unweighted: 1/2).
    lat = np.arange(-89.5, 90)
    values = np.repeat(np.sin(np.deg2rad(lat))[:, None] ** 2, 4, axis=1)
    data = xr.DataArray(values, dims=("lat", "lon"), coords={"lat": lat})
    result = data.weighted(np.cos(np.deg2rad(data.lat))).mean(("lat", "lon"))
    assert result.item() == pytest.approx(1 / 3, abs=1e-4)


def test_annual_mean_weighted_by_days_in_month():
    time = pd.date_range("2000-01-01", periods=24, freq="MS")
    monthly = da(np.arange(24.0), "time", time=time)
    result = monthly.weighted(monthly.time.dt.days_in_month).mean()
    daily = np.repeat(np.arange(24.0), time.days_in_month)
    assert daily.size == 366 + 365
    assert result.item() == pytest.approx(daily.mean())


# --- dimensions and broadcasting --------------------------------------------


@pytest.mark.parametrize(
    "dim",
    [None, ..., "time", "lat", "lon", ("lat", "lon"), ["lon", "time"]],
    ids=str,
)
def test_reduction_over_each_dim(field, coslat, dim):
    result = field.weighted(coslat).mean(dim)

    if dim is None or dim is ...:
        reduced = field.dims
    else:
        reduced = (dim,) if isinstance(dim, str) else tuple(dim)
    kept = tuple(d for d in field.dims if d not in reduced)
    assert result.dims == kept

    values = field.transpose(*kept, *reduced).values
    weights = coslat.broadcast_like(field).transpose(*kept, *reduced).values
    expected = np.empty(values.shape[: len(kept)])
    for index in np.ndindex(expected.shape):
        expected[index] = exact_mean(values[index], weights[index])
    np.testing.assert_allclose(result.values, expected, rtol=1e-13)
    for d in kept:
        xr.testing.assert_equal(result[d], field[d])


def test_weights_with_extra_dimension():
    # Two regional masks applied to one series
    weights = da([[1.0, 1.0, 0.0], [0.0, 1.0, 3.0]], ("region", "x"))
    data = da([1.0, 3.0, 7.0])
    result = data.weighted(weights).mean("x")
    assert result.dims == ("region",)
    np.testing.assert_allclose(result, [2.0, 6.0])
    # Everything pooled: (1 + 3 + 3 + 21) / 6
    assert data.weighted(weights).mean().item() == pytest.approx(28 / 6)


def test_dimension_order_does_not_matter(field):
    rng = np.random.default_rng(1)
    weights = xr.DataArray(rng.random((5, 6)), dims=("lat", "lon"))
    expected = field.weighted(weights).mean(("lat", "lon"))
    result = field.transpose("lon", "time", "lat").weighted(weights.T).mean(("lat", "lon"))
    np.testing.assert_allclose(result, expected, rtol=1e-13)


def test_unknown_dimension_raises(field, coslat):
    with pytest.raises(ValueError, match="not found"):
        field.weighted(coslat).mean("latitude")


# --- coordinate alignment ---------------------------------------------------


def test_weights_matched_by_label_not_position():
    data = da([1.0, 2.0, 4.0], x=[10, 20, 30])
    weights = da([5.0, 2.0, 1.0], x=[30, 20, 10])
    assert data.weighted(weights).mean().item() == pytest.approx(25 / 8)


def test_partial_overlap_uses_common_labels_only():
    # Both the numerator and the normalisation must use x = 1, 2 only.
    data = da([100.0, 2.0, 5.0], x=[0, 1, 2])
    weights = da([1.0, 3.0, 50.0], x=[1, 2, 3])
    assert data.weighted(weights).mean().item() == pytest.approx(17 / 4)


def test_no_overlap_is_nan():
    result = da([1.0, 2.0], x=[0, 1]).weighted(da([1.0, 1.0], x=[5, 6])).mean()
    assert np.isnan(result.item())


# --- missing values ---------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_excluded_from_sum_and_normalisation(skipna):
    data = da([1.0, np.nan, 3.0])
    result = data.weighted(da([1.0, 5.0, 3.0])).mean(skipna=skipna)
    assert result.item() == pytest.approx(2.5)


def test_skipna_false_propagates_only_where_missing():
    data = da([[1.0, np.nan], [2.0, 6.0]], ("y", "x"))
    result = data.weighted(da([1.0, 3.0])).mean("x", skipna=False)
    np.testing.assert_allclose(result, [np.nan, 5.0])


def test_all_missing_slice_is_nan():
    data = da([[np.nan, np.nan], [0.0, 0.0]], ("y", "x"))
    result = data.weighted(da([1.0, 3.0])).mean("x")
    np.testing.assert_array_equal(result, [np.nan, 0.0])


def test_nan_in_weights_raises():
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da([1.0, 2.0]).weighted(da([1.0, np.nan]))


@pytest.mark.parametrize("weights", [[0.0, 0.0], [1.0, -1.0]])
def test_zero_total_weight_is_nan(weights):
    assert np.isnan(da([1.0, 2.0]).weighted(da(weights)).mean().item())


def test_only_valid_samples_have_zero_weight():
    # The remaining valid sample has no weight, so the mean is undefined.
    result = da([1.0, np.nan]).weighted(da([0.0, 1.0])).mean()
    assert np.isnan(result.item())


# --- dtypes -----------------------------------------------------------------


@pytest.mark.parametrize("dtype", ["int8", "uint8", "int16", "int32", "int64", "float32"])
def test_data_dtype_with_float64_weights(dtype):
    values = np.array([100, 120, 90, 127] * 100, dtype=dtype)
    weights = np.tile([0.1, 0.2, 0.3, 0.4], 100)
    result = da(values).weighted(da(weights)).mean()
    assert result.item() == pytest.approx(exact_mean(values, weights), rel=1e-12)


def test_float32_grid_accuracy():
    # Quarter-degree global grid; float32 accumulation should stay near 1 mK.
    rng = np.random.default_rng(0)
    lat = np.linspace(-90, 90, 721)
    weights = np.cos(np.deg2rad(lat)).astype("float32")
    values = 250 + 50 * weights[:, None] + 5 * rng.standard_normal((721, 1440))
    values = values.astype("float32")
    result = da(values, ("lat", "lon")).weighted(da(weights, "lat")).mean()
    expected = np.average(values.mean(axis=1, dtype="float64"), weights=weights.astype("float64"))
    assert result.item() == pytest.approx(expected, rel=1e-5)


def test_complex_data():
    result = da([1 + 1j, 3 - 1j]).weighted(da([1.0, 3.0])).mean()
    assert result.item() == pytest.approx(2.5 - 0.5j)


@pytest.mark.parametrize("weights_dtype", ["int64", "float64", "bool"])
def test_boolean_data_gives_weighted_fraction(weights_dtype):
    # Fraction of cloudy pixels among the selected pixels: 2 of 3
    cloudy = da(np.array([True, True, False, False]))
    selected = da(np.array([1, 1, 1, 0], dtype=weights_dtype))
    assert cloudy.weighted(selected).mean().item() == pytest.approx(2 / 3)


@pytest.mark.parametrize("dtype", ["bool", "int8", "uint8", "int16", "int32", "int64"])
def test_mask_weights_on_float_data(dtype):
    # 0/1 land mask selecting 600 of 1000 cells
    values = np.arange(1000.0)
    mask = (np.arange(1000) % 5 < 3).astype(dtype)
    result = da(values).weighted(da(mask)).mean()
    assert result.item() == pytest.approx(values[mask.astype(bool)].mean())


@pytest.mark.parametrize("dtype", ["int8", "uint8", "int16", "uint16", "int32"])
def test_integer_data_with_boolean_mask(dtype):
    # e.g. image bands or packed values, averaged over a region
    values = (np.arange(2000) % 28 + 100).astype(dtype)
    mask = np.arange(2000) % 5 < 3
    result = da(values).weighted(da(mask)).mean()
    assert result.item() == pytest.approx(values[mask].astype("float64").mean())


def test_int32_data_with_int32_weights():
    # Elevation (m) weighted by cell area (m2); products exceed 2**31.
    elevation = np.array([1200, 3400, 2500], dtype="int32")
    area = np.array([1_000_000, 900_000, 800_000], dtype="int32")
    result = da(elevation).weighted(da(area)).mean()
    assert result.item() == pytest.approx(exact_mean(elevation, area))


# --- dask -------------------------------------------------------------------


@pytest.mark.parametrize("dim", [None, "time", ("lat", "lon")], ids=str)
@pytest.mark.parametrize("chunk_weights", [False, True])
def test_dask_matches_numpy(field, coslat, dim, chunk_weights):
    pytest.importorskip("dask")
    expected = field.weighted(coslat).mean(dim)
    weights = coslat.chunk(lat=3) if chunk_weights else coslat
    result = field.chunk(time=3, lat=2, lon=4).weighted(weights).mean(dim)
    assert result.chunks is not None  # still lazy
    xr.testing.assert_allclose(result.compute(), expected, rtol=1e-13)


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask")
    lazy = da([1.0, 2.0]).weighted(da([1.0, np.nan]).chunk(x=1)).mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        lazy.compute()
