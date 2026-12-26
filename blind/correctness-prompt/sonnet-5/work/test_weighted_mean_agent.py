"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are hand-computed or come from a float64 NumPy reference, never
from another xarray weighted operation.
"""

import numpy as np
import pytest
import xarray as xr
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra import numpy as hnp
from xarray.testing import assert_allclose


def da(values, dims="x", dtype=None, **kwargs):
    return xr.DataArray(np.asarray(values, dtype=dtype), dims=dims, **kwargs)


def reference_mean(data, weights, axis=None, skipna=True):
    """sum(w * x) / sum(w) in float64; missing data carries no weight."""
    data, weights = np.broadcast_arrays(
        np.asarray(data, dtype=np.float64), np.asarray(weights, dtype=np.float64)
    )
    valid = ~np.isnan(data)
    values = np.where(valid, data, 0.0) if skipna else data
    num = np.sum(values * weights, axis=axis)
    den = np.sum(valid * weights, axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den != 0, num / den, np.nan)


@pytest.fixture
def field():
    """A (time, lat, lon) temperature-like field with some missing values."""
    rng = np.random.default_rng(42)
    values = rng.normal(285.0, 15.0, size=(4, 5, 6))
    values[rng.random(values.shape) < 0.2] = np.nan
    values[:, 2, 3] = np.nan  # a point that is always missing
    return xr.DataArray(
        values,
        dims=("time", "lat", "lon"),
        coords={
            "time": np.arange(4),
            "lat": [-60.0, -30.0, 0.0, 30.0, 60.0],
            "lon": np.arange(0.0, 360.0, 60.0),
        },
    )


# --- basic definition --------------------------------------------------------


def test_hand_computed_value():
    actual = da([1.0, 2.0, 4.0]).weighted(da([1.0, 2.0, 5.0])).mean()
    assert actual.item() == pytest.approx(25.0 / 8.0)


def test_equal_weights_give_arithmetic_mean():
    actual = da([3.0, 7.0, 11.0]).weighted(da([0.2, 0.2, 0.2])).mean()
    assert actual.item() == pytest.approx(7.0)


@pytest.mark.parametrize("scale", [1e-12, 0.5, 3.0, 1e12])
def test_invariant_to_weight_scale(scale):
    data = da([1.0, np.nan, 4.0, 8.0])
    weights = da([1.0, 2.0, 3.0, 4.0])
    actual = data.weighted(weights * scale).mean()
    assert actual.item() == pytest.approx(45.0 / 8.0)


def test_negative_weights_follow_definition():
    actual = da([1.0, 2.0]).weighted(da([-1.0, 3.0])).mean()
    assert actual.item() == pytest.approx(2.5)


# --- dimensions --------------------------------------------------------------


@pytest.mark.parametrize(
    "dim, axis",
    [
        ("lat", 1),
        ("lon", 2),
        (["lat", "lon"], (1, 2)),
        ("time", 0),
        (None, None),
        (..., None),
    ],
)
def test_latitude_weights_over_dims(field, dim, axis):
    weights = np.cos(np.deg2rad(field.lat))
    actual = field.weighted(weights).mean(dim)
    expected = reference_mean(field, weights.values[None, :, None], axis=axis)
    np.testing.assert_allclose(actual.values, expected, rtol=1e-12)


def test_weight_dimension_order_is_irrelevant(field):
    rng = np.random.default_rng(1)
    weights = field.copy(data=rng.random(field.shape))
    actual = field.weighted(weights.transpose("lon", "time", "lat")).mean("lat")
    expected = reference_mean(field, weights, axis=1)
    np.testing.assert_allclose(
        actual.transpose("time", "lon").values, expected, rtol=1e-12
    )


def test_weights_with_extra_dimension_give_one_mean_per_weighting():
    data = da([1.0, np.nan, 5.0])
    weights = da([[1.0, 1.0, 1.0], [1.0, 9.0, 3.0]], dims=("scheme", "x"))
    actual = data.weighted(weights).mean("x")
    np.testing.assert_allclose(actual.values, [3.0, 4.0])


def test_reducing_dimension_absent_from_weights():
    data = da([[1.0, np.nan], [3.0, 5.0]], dims=("t", "x"))
    actual = data.weighted(da([1.0, 3.0])).mean("t")
    np.testing.assert_allclose(actual.values, [2.0, 5.0])


def test_unknown_dimension_raises():
    with pytest.raises(ValueError, match="not found"):
        da([1.0]).weighted(da([1.0])).mean("nope")


# --- alignment ---------------------------------------------------------------


def test_weights_are_matched_by_label_not_position():
    data = da([10.0, 20.0, 30.0], coords={"x": [0, 1, 2]})
    weights = da([3.0, 2.0, 1.0], coords={"x": [2, 1, 0]})
    actual = data.weighted(weights).mean()
    assert actual.item() == pytest.approx(140.0 / 6.0)


def test_partial_label_overlap_uses_intersection_only():
    data = da([100.0, 1.0, 3.0], coords={"x": [0, 1, 2]})
    weights = da([1.0, 3.0, 50.0], coords={"x": [1, 2, 3]})
    actual = data.weighted(weights).mean()
    assert actual.item() == pytest.approx(2.5)


def test_no_label_overlap_is_nan():
    data = da([1.0], coords={"x": [0]})
    weights = da([1.0], coords={"x": [1]})
    assert np.isnan(data.weighted(weights).mean().item())


# --- missing values and zero weights -----------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_data_removes_its_weight_from_denominator(skipna):
    data = da([2.0, np.nan, 6.0])
    actual = data.weighted(da([1.0, 100.0, 3.0])).mean(skipna=skipna)
    assert actual.item() == pytest.approx(5.0)


def test_skipna_false_propagates_nan_only_where_present():
    data = da([[1.0, np.nan], [2.0, 4.0]], dims=("y", "x"))
    actual = data.weighted(da([1.0, 1.0])).mean("x", skipna=False)
    np.testing.assert_allclose(actual.values, [np.nan, 3.0])


@pytest.mark.parametrize(
    "data, weights",
    [
        ([np.nan, np.nan], [1.0, 1.0]),
        ([1.0, 2.0], [0.0, 0.0]),
        ([1.0, 2.0], [-1.0, 1.0]),
        ([np.nan, 2.0], [1.0, 0.0]),
    ],
)
def test_zero_total_weight_is_nan(data, weights):
    assert np.isnan(da(data).weighted(da(weights)).mean().item())


def test_zero_weight_excludes_value():
    actual = da([1.0, 1e30, 3.0]).weighted(da([1.0, 0.0, 1.0])).mean()
    assert actual.item() == pytest.approx(2.0)


def test_nan_weights_raise():
    with pytest.raises(ValueError, match="missing values"):
        da([1.0, 2.0]).weighted(da([1.0, np.nan]))


@pytest.mark.parametrize(
    "data, expected",
    [([np.inf, 1.0], np.inf), ([-np.inf, 1.0], -np.inf), ([np.inf, -np.inf], np.nan)],
)
def test_infinite_data(data, expected):
    actual = da(data).weighted(da([1.0, 1.0])).mean()
    np.testing.assert_equal(actual.item(), expected)


# --- dtypes ------------------------------------------------------------------


@pytest.mark.parametrize("data_dtype", ["int32", "int64", "float32", "float64"])
@pytest.mark.parametrize("weight_dtype", ["bool", "int64", "float32", "float64"])
def test_common_dtypes_small_values(data_dtype, weight_dtype):
    data = da([1, 2, 6], dtype=data_dtype)
    weights = da([1, 0, 1], dtype=weight_dtype)
    assert data.weighted(weights).mean().item() == pytest.approx(3.5)


@pytest.mark.parametrize("weight_dtype", ["bool", "int64", "float64"])
def test_boolean_data_gives_weighted_fraction(weight_dtype):
    # e.g. the area fraction where a threshold is exceeded, within a mask
    data = da([True, True, False])
    weights = da([1, 1, 1], dtype=weight_dtype)
    assert data.weighted(weights).mean().item() == pytest.approx(2.0 / 3.0)


@pytest.mark.parametrize("dtype", ["uint8", "int8", "int16", "uint16", "int32"])
@pytest.mark.parametrize("weight_dtype", ["bool", "same", "int64", "float64"])
def test_narrow_integer_data_does_not_overflow(dtype, weight_dtype):
    # Images (uint8), packed satellite/model data (int16), etc. The values are
    # valid for the dtype but their sum is not.
    value = np.iinfo(dtype).max // 2 + 10
    data = da([value] * 3, dtype=dtype)
    weights = da([1, 1, 1], dtype=dtype if weight_dtype == "same" else weight_dtype)
    assert data.weighted(weights).mean().item() == pytest.approx(value)


@pytest.mark.parametrize(
    "dtype, weight",
    [("int8", 100), ("uint8", 200), ("int16", 20_000), ("int32", 1_500_000_000)],
)
def test_narrow_integer_weights_do_not_overflow(dtype, weight):
    # e.g. int32 population counts whose total exceeds 2**31
    data = da([1.0, 2.0, 3.0])
    weights = da([weight] * 3, dtype=dtype)
    assert data.weighted(weights).mean().item() == pytest.approx(2.0)


@pytest.mark.parametrize("weight_dtype", ["float32", "float64", "bool"])
def test_large_float32_array_is_accurate(weight_dtype):
    # 2e7 points is a modest climate-model output. float32 has ~7 significant
    # digits and numpy's mean keeps them; allow a generous 3e-6 relative error.
    n = 20_000_000
    value = np.float32(300.1)
    data = da(np.full(n, value))
    weights = da(np.ones(n, dtype=weight_dtype))
    assert data.weighted(weights).mean().item() == pytest.approx(
        float(value), rel=3e-6
    )


def test_float16_data_does_not_overflow():
    data = da([1000.0] * 100, dtype="float16")
    weights = da([1.0] * 100, dtype="float16")
    assert data.weighted(weights).mean().item() == pytest.approx(1000.0)


def test_large_offset_small_variation():
    data = da(1e9 + np.array([1.0, 2.0, 3.0]))
    actual = data.weighted(da([1.0, 1.0, 2.0])).mean()
    assert actual.item() == pytest.approx(1e9 + 2.25, rel=0, abs=1e-6)


def test_complex_data_with_nan():
    data = da([1 + 2j, complex(np.nan, 0), 5 - 2j])
    actual = data.weighted(da([1.0, 7.0, 3.0])).mean()
    assert actual.item() == pytest.approx(4 - 1j)


# --- dask --------------------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, False])
@pytest.mark.parametrize("chunk_data, chunk_weights", [(1, 0), (0, 1), (1, 1)])
def test_dask_matches_reference(field, skipna, chunk_data, chunk_weights):
    pytest.importorskip("dask")
    weights = np.cos(np.deg2rad(field.lat))
    data = field.chunk(time=1, lat=2, lon=4) if chunk_data else field
    w = weights.chunk(lat=3) if chunk_weights else weights
    actual = data.weighted(w).mean(("lat", "lon"), skipna=skipna)
    assert actual.chunks is not None  # stays lazy
    expected = reference_mean(
        field, weights.values[None, :, None], axis=(1, 2), skipna=skipna is None
    )
    np.testing.assert_allclose(actual.compute().values, expected, rtol=1e-12)


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask")
    weighted = da([1.0, 2.0]).weighted(da([1.0, np.nan]).chunk(x=1))
    with pytest.raises(ValueError, match="missing values"):
        weighted.mean().compute()


# --- metadata and side effects -----------------------------------------------


def test_coords_attrs_and_inputs():
    data = da(
        [[1.0, np.nan], [3.0, 4.0]],
        dims=("t", "x"),
        coords={"t": [10, 20], "x": [0, 1]},
        name="tas",
        attrs={"units": "K"},
    )
    weights = da([1.0, 3.0], coords={"x": [0, 1]}, attrs={"units": "m2"})
    data0, weights0 = data.copy(deep=True), weights.copy(deep=True)

    actual = data.weighted(weights).mean("x", keep_attrs=True)

    expected = da([1.0, 3.75], dims="t", coords={"t": [10, 20]})
    assert_allclose(actual, expected)
    assert actual.name == "tas"
    assert actual.attrs == {"units": "K"}
    assert data.weighted(weights).mean("x", keep_attrs=False).attrs == {}
    xr.testing.assert_identical(data, data0)
    xr.testing.assert_identical(weights, weights0)


# --- property-based ----------------------------------------------------------


@st.composite
def data_and_weights(draw):
    shape = draw(hnp.array_shapes(min_dims=2, max_dims=2, max_side=6))
    data = draw(
        hnp.arrays(
            np.float64,
            shape,
            elements=st.one_of(st.just(np.nan), st.floats(-1e6, 1e6)),
        )
    )
    # non-negative, and either zero or well away from underflow
    weights = draw(
        hnp.arrays(
            np.float64,
            shape,
            elements=st.one_of(st.just(0.0), st.floats(1e-3, 1e3)),
        )
    )
    return data, weights


@settings(deadline=None, max_examples=200)
@given(data_and_weights(), st.sampled_from([0, 1, None]))
def test_property_matches_reference_and_is_bounded(arrays, axis):
    data, weights = arrays
    dims = ("a", "b")
    dim = None if axis is None else dims[axis]
    actual = da(data, dims).weighted(da(weights, dims)).mean(dim).values

    expected = reference_mean(data, weights, axis=axis)
    np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-8)

    # With non-negative weights a mean lies within the range of contributing data
    used = np.where(weights > 0, data, np.nan)
    low = np.fmin.reduce(used, axis=axis)
    high = np.fmax.reduce(used, axis=axis)
    ok = ~np.isnan(actual)
    assert np.all(actual[ok] >= (low - 1e-8)[ok])
    assert np.all(actual[ok] <= (high + 1e-8)[ok])
