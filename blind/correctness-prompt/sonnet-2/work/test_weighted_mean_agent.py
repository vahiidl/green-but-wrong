"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Definition under test: sum(w_i * x_i) / sum(w_i), where NaN data are dropped
from both sums when skipna is on, and the result is NaN if the weights used
sum to zero.

Expected values are hand calculations or come from ``reference_mean``, which
uses ``math.fsum`` and so shares no summation code with NumPy or xarray.
"""

import math

import numpy as np
import pytest
import xarray as xr
from numpy.testing import assert_allclose
from xarray import DataArray

nan = np.nan


def reference_mean(data, weights, skipna=True):
    """Weighted mean of two equally shaped arrays, in double precision."""
    x = np.asarray(data, dtype=float).ravel().tolist()
    w = np.asarray(weights, dtype=float).ravel().tolist()
    pairs = list(zip(x, w, strict=True))
    if skipna:
        pairs = [(a, b) for a, b in pairs if not math.isnan(a)]
    total = math.fsum(b for _, b in pairs)
    if total == 0:
        return nan
    return math.fsum(a * b for a, b in pairs) / total


def wmean(data, weights, **kwargs):
    return DataArray(data).weighted(DataArray(weights)).mean(**kwargs)


@pytest.fixture
def field():
    """A small (time, lat, lon) temperature field with missing values."""
    rng = np.random.default_rng(0)
    values = rng.normal(285.0, 15.0, size=(4, 5, 6))
    values[rng.random(values.shape) < 0.2] = nan
    values[:, 0, 0] = nan  # a cell that is never observed
    return DataArray(
        values,
        dims=("time", "lat", "lon"),
        coords={
            "time": np.arange(4),
            "lat": np.linspace(-80, 80, 5),
            "lon": np.arange(0, 360, 60),
        },
        attrs={"units": "K"},
        name="tas",
    )


@pytest.fixture
def area_weights(field):
    return np.cos(np.deg2rad(field.lat))


# --- definition -------------------------------------------------------------


def test_hand_calculation():
    # (1*1 + 2*2 + 3*5) / (1 + 2 + 5) = 20 / 8
    assert_allclose(wmean([1.0, 2.0, 3.0], [1.0, 2.0, 5.0]), 2.5)


@pytest.mark.parametrize("scale", [1e-12, 1 / 3, 1.0, 7.5, 1e12])
def test_invariant_to_weight_scale(scale):
    x = [2.0, -4.0, 9.0, 0.5]
    w = np.array([3.0, 1.0, 2.0, 4.0])
    assert_allclose(wmean(x, w * scale), reference_mean(x, w), rtol=1e-14)


def test_equal_weights_give_arithmetic_mean():
    x = np.random.default_rng(1).normal(size=101)
    assert_allclose(wmean(x, np.full(101, 0.37)), x.mean(), rtol=1e-13)


def test_integer_weights_act_as_frequencies():
    x, w = [1.5, 2.5, 10.0], [3, 1, 2]
    assert_allclose(wmean(x, w), np.repeat(x, w).mean())


def test_zero_weight_excludes_value():
    assert_allclose(wmean([1.0, 3.0, 1e9], [1.0, 1.0, 0.0]), 2.0)


def test_negative_weights():
    # (-1*1 + 3*5) / 2
    assert_allclose(wmean([1.0, 5.0], [-1.0, 3.0]), 7.0)


@pytest.mark.parametrize("weights", [[0.0, 0.0], [1.0, -1.0]])
def test_zero_total_weight_is_nan(weights):
    assert np.isnan(wmean([1.0, 2.0], weights))


def test_large_offset_small_spread():
    x = 1e9 + np.array([0.0, 1.0, 2.0])
    assert_allclose(wmean(x, [1.0, 1.0, 2.0]), 1e9 + 1.25, rtol=0, atol=1e-6)


# --- missing values ---------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_removed_from_numerator_and_denominator(skipna):
    result = wmean([1.0, nan, 4.0], [1.0, 100.0, 2.0], skipna=skipna)
    assert_allclose(result, 3.0)


def test_skipna_false_propagates_nan():
    assert np.isnan(wmean([1.0, nan, 4.0], [1.0, 1.0, 1.0], skipna=False))


def test_all_nan_is_nan():
    assert np.isnan(wmean([nan, nan], [1.0, 2.0]))


def test_only_valid_values_have_zero_weight():
    assert np.isnan(wmean([nan, 2.0], [1.0, 0.0]))


def test_nan_weights_rejected():
    with pytest.raises(ValueError, match="missing values"):
        wmean([1.0, 2.0], [1.0, nan])


# --- dimensions, broadcasting, alignment ------------------------------------


@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize(
    "dim", ["lat", "lon", ("lat", "lon"), ("time", "lat", "lon"), None, ...]
)
def test_reduction_over_dims_matches_reference(field, area_weights, dim, skipna):
    result = field.weighted(area_weights).mean(dim=dim, skipna=skipna)

    if dim is None or dim is ...:
        reduced = field.dims
    else:
        reduced = (dim,) if isinstance(dim, str) else dim
    kept = [d for d in field.dims if d not in reduced]
    assert result.dims == tuple(kept)

    x, w = xr.broadcast(field, area_weights)
    w = w.transpose(*field.dims)
    for index in np.ndindex(*result.shape):
        sel = dict(zip(kept, index, strict=True))
        expected = reference_mean(x.isel(sel), w.isel(sel), skipna=skipna)
        assert_allclose(result.values[index], expected, rtol=1e-13)


def test_weights_with_extra_dimension():
    x = DataArray([1.0, 3.0], dims="a")
    w = DataArray([[1.0, 3.0], [1.0, 0.0]], dims=("b", "a"))
    assert_allclose(x.weighted(w).mean("a"), [2.5, 1.0])
    # over everything: (1 + 9 + 1) / 5
    assert_allclose(x.weighted(w).mean(), 2.2)


def test_dimension_order_of_weights_is_irrelevant(field):
    rng = np.random.default_rng(2)
    w = field.copy(data=rng.random(field.shape))
    expected = field.weighted(w).mean("lon")
    result = field.weighted(w.transpose("lon", "time", "lat")).mean("lon")
    xr.testing.assert_allclose(result, expected)


def test_weights_are_matched_by_label_not_position():
    x = DataArray([1.0, 2.0, 3.0], dims="a", coords={"a": [0, 1, 2]})
    w = DataArray([5.0, 2.0, 1.0], dims="a", coords={"a": [2, 1, 0]})
    assert_allclose(x.weighted(w).mean(), 2.5)


def test_partial_overlap_uses_intersection_only():
    x = DataArray([100.0, 2.0, 4.0], dims="a", coords={"a": [0, 1, 2]})
    w = DataArray([1.0, 3.0, 50.0], dims="a", coords={"a": [1, 2, 3]})
    # labels 1 and 2: (2*1 + 4*3) / 4
    assert_allclose(x.weighted(w).mean(), 3.5)


def test_unknown_dimension_raises():
    with pytest.raises(ValueError, match="not found"):
        wmean([1.0], [1.0], dim="nope")


# --- metadata ---------------------------------------------------------------


def test_name_coords_and_attrs(field, area_weights):
    result = field.weighted(area_weights).mean("lat", keep_attrs=True)
    assert result.name == "tas"
    assert result.attrs == {"units": "K"}
    assert_allclose(result.lon, field.lon)
    assert field.weighted(area_weights).mean("lat", keep_attrs=False).attrs == {}


def test_inputs_are_not_modified(field, area_weights):
    x, w = field.copy(deep=True), area_weights.copy(deep=True)
    field.weighted(area_weights).mean("lat")
    xr.testing.assert_identical(field, x)
    xr.testing.assert_identical(area_weights, w)


# --- dask -------------------------------------------------------------------


@pytest.mark.parametrize("skipna", [True, False])
def test_dask_matches_numpy(field, area_weights, skipna):
    pytest.importorskip("dask")
    chunked = field.chunk({"time": 2, "lat": 2, "lon": 4})
    lazy = chunked.weighted(area_weights.chunk({"lat": 3})).mean(
        ("lat", "lon"), skipna=skipna
    )
    assert lazy.chunks is not None
    expected = field.weighted(area_weights).mean(("lat", "lon"), skipna=skipna)
    xr.testing.assert_allclose(lazy.compute(), expected)


# --- dtypes -----------------------------------------------------------------


@pytest.mark.parametrize("data_dtype", ["float32", "float64", "int32", "int64"])
@pytest.mark.parametrize("weight_dtype", ["float32", "float64", "int64"])
def test_common_dtypes_small_values(data_dtype, weight_dtype):
    x = np.array([1, 2, 7], dtype=data_dtype)
    w = np.array([1, 3, 4], dtype=weight_dtype)
    assert_allclose(wmean(x, w), 35 / 8, rtol=1e-6)


def test_boolean_weights_select_values():
    assert_allclose(wmean([1.0, 2.0, 60.0], [True, True, False]), 1.5)


@pytest.mark.parametrize("weight_dtype", [int, float])
def test_boolean_data_gives_fraction_true(weight_dtype):
    w = np.ones(3, dtype=weight_dtype)
    assert_allclose(wmean([True, True, False], w), 2 / 3)


def test_boolean_data_with_boolean_weights():
    # e.g. fraction of a region (boolean mask) where a condition holds
    assert_allclose(wmean([True, True, False], [True, True, True]), 2 / 3)


def test_complex_data():
    assert_allclose(wmean([1 + 1j, 3 + 5j, nan], [1.0, 3.0, 9.0]), 2.5 + 4j)


# Integer weights: population or pixel counts. The data are ordinary floats,
# only the *total* weight exceeds the range of the weight dtype.
@pytest.mark.parametrize(
    "dtype, count",
    [
        ("int16", 20_000),
        ("uint16", 40_000),
        ("int32", 1_500_000_000),
        ("uint32", 3_000_000_000),
    ],
)
def test_integer_weights_with_large_total(dtype, count):
    w = np.array([count, count], dtype=dtype)
    assert_allclose(wmean([10.0, 20.0], w), 15.0)


# Integer data and integer weights, e.g. packed satellite counts or elevation
# in metres weighted by a pixel count. Each input fits its dtype.
@pytest.mark.parametrize(
    "dtype, value, count",
    [
        ("int16", 1000, 100),
        ("uint16", 1000, 100),
        ("int32", 50_000, 100_000),
    ],
)
def test_integer_data_and_weights_with_large_products(dtype, value, count):
    x = np.array([value, value], dtype=dtype)
    w = np.array([count, count], dtype=dtype)
    assert_allclose(wmean(x, w), value)


@pytest.mark.parametrize("dtype", ["int16", "int32"])
def test_integer_data_with_float_weights_does_not_overflow(dtype):
    big = np.iinfo(dtype).max
    assert_allclose(wmean(np.array([big, big], dtype), [2.0, 2.0]), big)


# --- precision on large arrays ----------------------------------------------


@pytest.mark.parametrize("weight_dtype", ["float32", "float64"])
def test_float32_large_array_precision(weight_dtype):
    # 1e7 points is a modest gridded dataset. The mean of a constant is that
    # constant; rtol=1e-6 allows about eight float32 rounding units.
    n = 10_000_000
    x = np.full(n, 300.1, dtype="float32")
    w = np.ones(n, dtype=weight_dtype)
    assert_allclose(wmean(x, w), float(x[0]), rtol=1e-6)
