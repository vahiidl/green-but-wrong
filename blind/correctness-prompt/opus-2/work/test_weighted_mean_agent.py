"""Numerical correctness of ``DataArray.weighted(weights).mean(...)``.

Definition tested: sum(w_i * x_i) / sum(w_i), over the reduced dimensions, where
elements with missing x_i are left out of *both* sums (unless ``skipna=False``).
Expected values are hand-computed or come from ``reference_mean``, a plain loop
in exact-summation double precision that shares no code with xarray.
"""

import itertools
import math

import numpy as np
import pandas as pd
import pytest
import xarray as xr


def reference_mean(data, weights, axes, skipna=True):
    """Weighted mean of equal-shaped arrays over ``axes``, one cell at a time."""
    data = np.asarray(data, dtype="f8")
    weights = np.asarray(weights, dtype="f8")
    assert data.shape == weights.shape
    keep = [i for i in range(data.ndim) if i not in axes]
    out = np.empty([data.shape[i] for i in keep])
    for idx in np.ndindex(*out.shape):
        sel = [slice(None)] * data.ndim
        for axis, i in zip(keep, idx):
            sel[axis] = i
        pairs = list(zip(data[tuple(sel)].ravel(), weights[tuple(sel)].ravel()))
        if skipna:
            pairs = [(x, w) for x, w in pairs if not math.isnan(x)]
        total = math.fsum(w for _, w in pairs)
        out[idx] = math.fsum(x * w for x, w in pairs) / total if total else np.nan
    return out


def da(values, dims="x", **coords):
    return xr.DataArray(np.asarray(values), dims=dims, coords=coords)


def wmean(data, weights, dim=None, **kwargs):
    return data.weighted(weights).mean(dim, **kwargs)


@pytest.fixture
def field():
    """(time, lat, lon) temperature-like field with scattered gaps."""
    rng = np.random.default_rng(42)
    values = 280 + 15 * rng.standard_normal((4, 6, 5))
    values[rng.random(values.shape) < 0.2] = np.nan
    return xr.DataArray(
        values,
        dims=("time", "lat", "lon"),
        coords={
            "time": pd.date_range("2001-01-01", periods=4),
            "lat": np.linspace(-75, 75, 6),
            "lon": np.arange(5) * 72.0,
        },
    )


@pytest.fixture
def coslat(field):
    return np.cos(np.deg2rad(field.lat))


# --- definition and mathematical properties --------------------------------


def test_hand_computed():
    # (1*1 + 2*2 + 6*5) / 8
    result = wmean(da([1.0, 2.0, 6.0]), da([1.0, 2.0, 5.0]))
    assert result.dims == ()
    np.testing.assert_allclose(result, 35 / 8)


def test_equal_weights_match_plain_mean(field):
    weights = xr.full_like(field.lat, 0.3)
    xr.testing.assert_allclose(wmean(field, weights), field.mean())


@pytest.mark.parametrize("scale", [1e-300, 1e-12, 7.0, 1e12])
def test_independent_of_weight_normalisation(field, coslat, scale):
    xr.testing.assert_allclose(
        wmean(field, coslat * scale, "lat"), wmean(field, coslat, "lat"), rtol=1e-12
    )


def test_unit_conversion_commutes_with_mean(field, coslat):
    fahrenheit = wmean((field - 273.15) * 1.8 + 32, coslat, ("lat", "lon"))
    expected = (wmean(field, coslat, ("lat", "lon")) - 273.15) * 1.8 + 32
    xr.testing.assert_allclose(fahrenheit, expected, rtol=1e-11)


def test_integer_weights_act_as_repeat_counts():
    x, n = np.array([2.5, -1.0, 4.0]), np.array([3, 1, 6])
    np.testing.assert_allclose(wmean(da(x), da(n)), np.repeat(x, n).mean())


def test_negative_weights():
    # finite-difference style weights: (-1*1 + 3*4) / 2
    np.testing.assert_allclose(wmean(da([1.0, 4.0]), da([-1.0, 3.0])), 5.5)


def test_complex_data():
    result = wmean(da([1 + 1j, 3 - 1j]), da([1.0, 3.0]))
    np.testing.assert_allclose(result, 2.5 - 0.5j)


# --- dimensions and broadcasting -------------------------------------------


DIM_SUBSETS = [
    dims for n in (1, 2, 3) for dims in itertools.combinations(("time", "lat", "lon"), n)
]


@pytest.mark.parametrize("weight_dims", [("lat",), ("lat", "lon"), ("time", "lat", "lon")])
@pytest.mark.parametrize("dim", DIM_SUBSETS, ids="-".join)
def test_all_reductions_against_reference(field, dim, weight_dims):
    rng = np.random.default_rng(1)
    weights = xr.DataArray(
        rng.uniform(0.1, 3, [field.sizes[d] for d in weight_dims]), dims=weight_dims
    )
    full = weights.broadcast_like(field.drop_vars(field.coords)).transpose(*field.dims)
    axes = [field.dims.index(d) for d in dim]
    result = wmean(field, weights, dim)
    kept = tuple(d for d in field.dims if d not in dim)
    assert set(result.dims) == set(kept)
    np.testing.assert_allclose(
        result.transpose(*kept), reference_mean(field, full, axes), rtol=1e-12
    )


@pytest.mark.parametrize("dim", [None, ..., ("time", "lat", "lon")])
def test_ways_to_reduce_everything(field, coslat, dim):
    weights = np.broadcast_to(coslat.values[None, :, None], field.shape)
    np.testing.assert_allclose(
        wmean(field, coslat, dim), reference_mean(field, weights, (0, 1, 2)), rtol=1e-12
    )


def test_dimension_order_is_irrelevant(field):
    weights = xr.DataArray(
        np.random.default_rng(3).random((5, 6)),
        dims=("lon", "lat"),
        coords={"lon": field.lon, "lat": field.lat},
    )
    a = wmean(field, weights, ("lat", "lon"))
    b = wmean(field.transpose("lon", "time", "lat"), weights.T, ("lon", "lat"))
    xr.testing.assert_allclose(a, b, rtol=1e-12)


def test_weights_with_extra_dimension():
    # one set of weights per region, as in regional averaging with masks
    data = da([1.0, 3.0, 8.0])
    weights = da([[1.0, 0.0], [1.0, 1.0], [0.0, 4.0]], ("x", "region"))
    result = wmean(data, weights, "x")
    assert result.dims == ("region",)
    np.testing.assert_allclose(result, [2.0, 7.0])


def test_reducing_dim_absent_from_weights():
    data = da([[1.0, 2.0], [3.0, 5.0]], ("x", "y"))
    np.testing.assert_allclose(wmean(data, da([1.0, 9.0]), "y"), [1.5, 4.0])


def test_unknown_dimension_raises():
    with pytest.raises(ValueError, match="not found"):
        wmean(da([1.0, 2.0]), da([1.0, 1.0]), "typo")


# --- missing data and zero weights ------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_missing_values_leave_the_denominator(skipna):
    result = wmean(da([1.0, np.nan, 4.0]), da([1.0, 10.0, 2.0]), skipna=skipna)
    np.testing.assert_allclose(result, 3.0)


def test_missing_values_handled_per_output_cell():
    data = da([[1.0, 2.0, np.nan], [3.0, np.nan, np.nan]], ("x", "y"))
    np.testing.assert_allclose(wmean(data, da([1.0, 3.0]), "x"), [2.5, 2.0, np.nan])


def test_skipna_false_propagates_only_where_missing():
    data = da([[1.0, 2.0], [3.0, np.nan]], ("x", "y"))
    result = wmean(data, da([1.0, 3.0]), "x", skipna=False)
    np.testing.assert_allclose(result, [2.5, np.nan])


def test_zero_weight_excludes_value():
    np.testing.assert_allclose(wmean(da([1.0, 1e6, 3.0]), da([1.0, 0.0, 1.0])), 2.0)


@pytest.mark.parametrize("data", [[1.0, 2.0], [0.0, 0.0]])
def test_zero_total_weight_is_nan(data):
    assert np.isnan(wmean(da(data), da([0.0, 0.0])))


def test_all_valid_data_has_zero_weight_is_nan():
    assert np.isnan(wmean(da([5.0, np.nan]), da([0.0, 1.0])))


def test_genuine_zero_mean_is_not_nan():
    assert wmean(da([-1.0, 1.0]), da([2.0, 2.0])) == 0.0


def test_nan_weights_raise():
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da([1.0, 2.0]).weighted(da([1.0, np.nan]))


# --- coordinate alignment ----------------------------------------------------


def test_weights_matched_by_label_not_position():
    data = da([1.0, 2.0, 6.0], x=[10, 20, 30])
    weights = da([5.0, 2.0, 1.0], x=[30, 20, 10])
    np.testing.assert_allclose(wmean(data, weights), 35 / 8)


def test_partial_overlap_uses_common_labels_in_both_sums():
    data = da([1.0, 2.0, 6.0], x=[0, 1, 2])
    weights = da([1.0, 3.0, 100.0], x=[1, 2, 3])
    np.testing.assert_allclose(wmean(data, weights), (2 * 1 + 6 * 3) / 4)


# --- realistic workflows -----------------------------------------------------


def test_area_weighted_mean_matches_analytic_integral():
    # The mean of sin(lat)**2 over the sphere is 1/3; unweighted it is 1/2.
    lat = np.arange(-89.5, 90)
    values = np.repeat(np.sin(np.deg2rad(lat))[:, None] ** 2, 8, axis=1)
    data = xr.DataArray(values, dims=("lat", "lon"), coords={"lat": lat})
    result = wmean(data, np.cos(np.deg2rad(data.lat)), ("lat", "lon"))
    np.testing.assert_allclose(result, 1 / 3, rtol=1e-4)


def test_annual_mean_from_monthly_means_and_month_lengths():
    days = pd.date_range("2004-01-01", "2004-12-31")  # leap year
    daily = xr.DataArray(
        np.random.default_rng(5).normal(10, 5, len(days)), dims="time", coords={"time": days}
    )
    monthly = daily.resample(time="MS").mean()
    result = wmean(monthly, monthly.time.dt.days_in_month, "time")
    np.testing.assert_allclose(result, daily.mean(), rtol=1e-12)


@pytest.mark.parametrize("skipna", [None, False])
def test_dask_matches_numpy(field, coslat, skipna):
    pytest.importorskip("dask")
    lazy = wmean(
        field.chunk(time=2, lat=4), coslat.chunk(lat=3), ("time", "lat"), skipna=skipna
    )
    assert lazy.chunks is not None
    xr.testing.assert_allclose(
        lazy.compute(), wmean(field, coslat, ("time", "lat"), skipna=skipna), rtol=1e-12
    )


# --- dtypes --------------------------------------------------------------------


@pytest.mark.parametrize("weight_dtype, rtol", [("f4", 2e-5), ("f8", 1e-10)])
def test_float32_global_mean(weight_dtype, rtol):
    # f4 weights keep the calculation in single precision, hence the looser bound.
    lat = np.linspace(-89.75, 89.75, 360)
    rng = np.random.default_rng(6)
    data = xr.DataArray(
        rng.normal(288, 15, (2, 360, 720)).astype("f4"), dims=("time", "lat", "lon")
    )
    weights = xr.DataArray(np.cos(np.deg2rad(lat)).astype(weight_dtype), dims="lat")
    expected = np.average(
        data.values.astype("f8").mean(axis=2), axis=1, weights=weights.values.astype("f8")
    )
    np.testing.assert_allclose(wmean(data, weights, ("lat", "lon")), expected, rtol=rtol)


def test_integer_data_gives_fractional_mean():
    np.testing.assert_allclose(wmean(da([1, 2]), da([1, 2])), 5 / 3)


@pytest.mark.parametrize("dtype", ["f8", "i8"])
def test_boolean_data_gives_weighted_fraction(dtype):
    result = wmean(da([True, False, True]), da(np.array([1, 2, 5], dtype=dtype)))
    np.testing.assert_allclose(result, 0.75)


def test_boolean_mask_as_weights():
    # The masked-in values include a gap
    data = da([1.0, 2.0, np.nan, 6.0, 100.0])
    np.testing.assert_allclose(wmean(data, da([True, True, True, True, False])), 3.0)


def test_boolean_data_with_boolean_mask():
    # 2 of the 3 selected elements are True
    result = wmean(da([True, True, False, True]), da([True, True, True, False]))
    np.testing.assert_allclose(result, 2 / 3)


# A mean lies between the smallest and largest value, so it is always
# representable here; the intermediate sums must not wrap around.


@pytest.mark.parametrize(
    "dtype, count",
    [("u1", 100), ("i2", 10_000), ("i4", 1_000_000_000)],
)
def test_float_data_with_small_integer_weights(dtype, count):
    # e.g. observation counts, or population per cell stored as int32
    weights = da(np.full(4, count, dtype=dtype))
    np.testing.assert_allclose(wmean(da([1.0, 2.0, 3.0, 4.0]), weights), 2.5)


def test_float_data_with_uint8_mask_of_256_cells():
    # A 0/1 land mask read from file as uint8, selecting exactly 256 cells
    np.testing.assert_allclose(wmean(da(np.full(256, 7.0)), da(np.ones(256, "u1"))), 7.0)


@pytest.mark.parametrize("dtype, value", [("u1", 200), ("i2", 3000)])
def test_small_integer_data_with_boolean_mask(dtype, value):
    # e.g. mean brightness / elevation inside a region
    data = da(np.full(100, value, dtype=dtype))
    np.testing.assert_allclose(wmean(data, da(np.ones(100, bool))), value)


@pytest.mark.parametrize("dtype, value, weight", [("i2", 300, 100), ("i4", 30_000, 30_000)])
def test_small_integer_data_and_weights(dtype, value, weight):
    data = da(np.full(4, value, dtype=dtype))
    weights = da(np.full(4, weight, dtype=dtype))
    np.testing.assert_allclose(wmean(data, weights), value, rtol=1e-6)
