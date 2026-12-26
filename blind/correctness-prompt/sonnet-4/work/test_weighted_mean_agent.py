"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Expected values come from hand calculations or from an independent reference
(``math.fsum``, ``np.average``), never from xarray's own weighted reductions.
"""

import math

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

import xarray as xr
from xarray import DataArray
from xarray.testing import assert_allclose


def wmean(data, weights, **kwargs):
    return DataArray(data, dims="x").weighted(DataArray(weights, dims="x")).mean(**kwargs)


def reference(data, weights, skipna=True):
    """Exactly rounded sum(w*x)/sum(w) over float64 values."""
    pairs = [(float(x), float(w)) for x, w in zip(np.ravel(data), np.ravel(weights))]
    if skipna:
        pairs = [(x, w) for x, w in pairs if not math.isnan(x)]
    total = math.fsum(w for _, w in pairs)
    if total == 0:
        return math.nan
    return math.fsum(x * w for x, w in pairs) / total


@pytest.fixture
def grid():
    rng = np.random.default_rng(0)
    lat = np.linspace(-87.5, 87.5, 12)
    data = DataArray(
        rng.normal(280, 15, (5, 12, 8)),
        dims=("time", "lat", "lon"),
        coords={"time": np.arange(5), "lat": lat, "lon": np.arange(8) * 45.0},
    )
    data = data.where(rng.random(data.shape) > 0.2)
    weights = np.cos(np.deg2rad(data.lat))
    return data, weights


# --- basic definition --------------------------------------------------------


def test_hand_calculated():
    assert wmean([1.0, 2.0, 4.0], [1.0, 2.0, 5.0]).item() == pytest.approx(25 / 8)


@pytest.mark.parametrize("scale", [1e-12, 0.5, 1.0, 1e12])
def test_invariant_to_weight_scale(scale):
    w = np.array([1.0, 2.0, 5.0]) * scale
    assert wmean([1.0, 2.0, 4.0], w).item() == pytest.approx(25 / 8)


def test_equal_weights_is_plain_mean():
    x = [3.0, np.nan, 8.0, 10.0]
    assert wmean(x, [7.0] * 4).item() == pytest.approx(7.0)


@settings(max_examples=200, deadline=None)
@given(
    data=arrays(
        np.float64, 20, elements=st.floats(-1e6, 1e6) | st.just(float("nan"))
    ),
    weights=arrays(np.float64, 20, elements=st.just(0.0) | st.floats(1e-3, 1e3)),
)
def test_matches_exact_reference(data, weights):
    actual = wmean(data, weights).item()
    assert actual == pytest.approx(
        reference(data, weights), rel=1e-12, abs=1e-8, nan_ok=True
    )


# --- missing values and zero weights ----------------------------------------


def test_nan_removes_its_weight_from_denominator():
    assert wmean([1.0, np.nan, 3.0], [1.0, 100.0, 3.0]).item() == pytest.approx(2.5)


def test_skipna_false_propagates_nan():
    assert np.isnan(wmean([1.0, np.nan], [1.0, 1.0], skipna=False).item())


@pytest.mark.parametrize(
    "data, weights",
    [
        ([np.nan, np.nan], [1.0, 1.0]),
        ([1.0, 2.0], [0.0, 0.0]),
        ([1.0, np.nan], [0.0, 1.0]),
        ([1.0, 2.0], [1.0, -1.0]),
    ],
    ids=["all-nan", "zero-weights", "only-valid-has-zero-weight", "sum-to-zero"],
)
def test_no_total_weight_gives_nan(data, weights):
    assert np.isnan(wmean(data, weights).item())


def test_zero_weight_excludes_value():
    assert wmean([1.0, 1e30, 3.0], [1.0, 0.0, 1.0]).item() == 2.0


def test_nan_weights_raise():
    with pytest.raises(ValueError, match="missing values"):
        wmean([1.0, 2.0], [1.0, np.nan])


# --- dimensions, alignment, containers ---------------------------------------


@pytest.mark.parametrize("dim", ["lat", "lon", "time", ("lat", "lon"), None, ...])
def test_nd_reduction_matches_reference(grid, dim):
    data, weights = grid
    actual = data.weighted(weights).mean(dim)

    w = weights.broadcast_like(data)
    if dim is None or dim is ...:
        expected = DataArray(reference(data, w))
    else:
        core = [dim] if isinstance(dim, str) else list(dim)
        expected = xr.apply_ufunc(
            lambda x, y: reference(x, y),
            data,
            w,
            input_core_dims=[core, core],
            vectorize=True,
        )
    assert_allclose(actual, expected.transpose(*actual.dims), rtol=1e-12)


def test_dimension_order_does_not_matter(grid):
    data, weights = grid
    w = weights * (data.lon + 1)
    expected = data.weighted(w).mean(("lat", "lon"))
    actual = data.transpose("lon", "time", "lat").weighted(w.T).mean(("lat", "lon"))
    assert_allclose(actual, expected)


def test_weights_aligned_by_label_not_position():
    data = DataArray([1.0, 2.0, 4.0], coords={"x": [10, 20, 30]}, dims="x")
    weights = DataArray([5.0, 1.0, 2.0], coords={"x": [30, 10, 20]}, dims="x")
    assert data.weighted(weights).mean().item() == pytest.approx(25 / 8)


def test_partial_overlap_uses_intersection_in_both_sums():
    data = DataArray([100.0, 2.0, 4.0], coords={"x": [0, 1, 2]}, dims="x")
    weights = DataArray([1.0, 3.0, 100.0], coords={"x": [1, 2, 3]}, dims="x")
    assert data.weighted(weights).mean().item() == pytest.approx(3.5)


def test_weights_with_extra_dimension():
    data = DataArray([1.0, np.nan, 4.0], dims="x")
    weights = DataArray([[1.0, 3.0], [1.0, 1.0], [2.0, 1.0]], dims=("x", "y"))
    assert_allclose(
        data.weighted(weights).mean("x"), DataArray([3.0, 1.75], dims="y")
    )
    # data is constant along y, so reducing y leaves it unchanged
    assert_allclose(data.weighted(weights).mean("y"), data)


def test_unknown_dimension_raises():
    with pytest.raises(ValueError, match="not found"):
        wmean([1.0], [1.0], dim="nope")


@pytest.mark.parametrize("skipna", [None, False])
def test_dask_matches_reference(grid, skipna):
    pytest.importorskip("dask")
    data, weights = grid
    actual = data.chunk(time=2, lat=5, lon=3).weighted(weights.chunk(lat=4))
    actual = actual.mean(("lat", "lon"), skipna=skipna).compute()
    expected = data.weighted(weights).mean(("lat", "lon"), skipna=skipna)
    assert_allclose(actual, expected, rtol=1e-12)
    if skipna is None:
        first = reference(data[0], weights.broadcast_like(data[0]))
        assert actual[0].item() == pytest.approx(first, rel=1e-12)


def test_inputs_are_not_modified():
    data = DataArray([1.0, np.nan], dims="x")
    weights = DataArray([1.0, 2.0], dims="x")
    data0, weights0 = data.copy(), weights.copy()
    data.weighted(weights).mean()
    xr.testing.assert_identical(data, data0)
    xr.testing.assert_identical(weights, weights0)


def test_keep_attrs():
    data = DataArray([1.0, 2.0], dims="x", attrs={"units": "K"})
    weights = DataArray([1.0, 1.0], dims="x", attrs={"units": "m2"})
    assert data.weighted(weights).mean(keep_attrs=True).attrs == {"units": "K"}
    assert data.weighted(weights).mean(keep_attrs=False).attrs == {}


# --- dtypes ------------------------------------------------------------------


@pytest.mark.parametrize("data_dtype", ["int32", "int64", "float32", "float64"])
@pytest.mark.parametrize("weight_dtype", ["bool", "int64", "float64"])
def test_common_dtype_combinations(data_dtype, weight_dtype):
    data = np.array([1, 2, 6], dtype=data_dtype)
    weights = np.array([1, 1, 0], dtype=weight_dtype)
    assert wmean(data, weights).item() == pytest.approx(1.5)


def test_bool_data_float_weights_is_weighted_fraction():
    actual = wmean([True, True, False], [1.0, 2.0, 1.0]).item()
    assert actual == pytest.approx(0.75)


def test_bool_data_bool_weights_is_fraction():
    # "what fraction of the selected cells exceed a threshold?"
    actual = wmean([True, True, False], [True, True, True]).item()
    assert actual == pytest.approx(2 / 3)


@pytest.mark.parametrize(
    "dtype, value",
    [("int8", 100), ("uint8", 200), ("int16", 30_000)],
)
def test_small_int_data_and_weights_do_not_overflow(dtype, value):
    # e.g. image or packed satellite data with integer pixel counts as weights
    x = np.array([value, value], dtype=dtype)
    w = np.array([2, 2], dtype=dtype)
    assert wmean(x, w).item() == pytest.approx(value)


def test_uint8_data_bool_mask_weights_does_not_overflow():
    x = np.array([200, 200], dtype="uint8")
    assert wmean(x, [True, True]).item() == pytest.approx(200)


def test_int8_weights_sum_does_not_overflow():
    w = np.array([100, 100], dtype="int8")
    assert wmean([1.0, 1.0], w).item() == pytest.approx(1.0)


def test_float16_data_does_not_overflow():
    x = np.full(1000, 300, dtype="float16")
    w = np.ones(1000, dtype="float16")
    assert wmean(x, w).item() == pytest.approx(300, rel=1e-3)


@pytest.mark.parametrize("size", [1_000, 100_000, 721 * 1440])
def test_float32_precision(size):
    # 721 x 1440 is a 0.25 degree global grid. A constant field must average to
    # itself; np.average meets this tolerance on the same float32 inputs.
    x = np.full(size, 288.15, dtype="float32")
    w = np.ones(size, dtype="float32")
    assert np.average(x, weights=w) == pytest.approx(float(x[0]), rel=1e-6)
    assert wmean(x, w).item() == pytest.approx(float(x[0]), rel=1e-6)


def test_float32_data_float64_weights_precision():
    x = np.full(721 * 1440, 288.15, dtype="float32")
    w = np.ones(x.size, dtype="float64")
    assert wmean(x, w).item() == pytest.approx(float(x[0]), rel=1e-6)


@pytest.mark.parametrize("kind", ["datetime64[ns]", "timedelta64[ns]"])
def test_time_data_raises_rather_than_returning_wrong_numbers(kind):
    # Not supported at present; this guards against silently wrong output.
    data = np.array([1, 3], dtype=kind)
    with pytest.raises(TypeError):
        wmean(data, [1.0, 1.0])
