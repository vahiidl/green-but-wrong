"""Tests for the numerical correctness of ``DataArray.weighted(w).mean(...)``.

The reference is the textbook definition, sum(w * x) / sum(w), taken over the
entries where x is not missing (when NaNs are skipped). It is evaluated either
by hand or in float64 with numpy, independently of xarray's implementation.
"""

import numpy as np
import pytest
import xarray as xr
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra import numpy as hnp
from numpy.testing import assert_allclose
from xarray.testing import assert_allclose as xr_assert_allclose

nan = np.nan


def da(values, dtype=None, dims="x", **kwargs):
    return xr.DataArray(np.asarray(values, dtype=dtype), dims=dims, **kwargs)


def reference(x, w, axis=None, skipna=True):
    x, w = np.broadcast_arrays(np.asarray(x, "f8"), np.asarray(w, "f8"))
    present = ~np.isnan(x)
    values = np.where(present, x, 0.0) if skipna else x
    num = np.sum(values * w, axis=axis)
    den = np.sum(present * w, axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den != 0, num / den, nan)


@pytest.fixture(params=["numpy", "dask"])
def backend(request):
    if request.param == "numpy":
        return lambda a: a
    pytest.importorskip("dask")
    return lambda a: a.chunk({d: 2 for d in a.dims})


@pytest.fixture
def grid():
    rng = np.random.default_rng(0)
    x = rng.normal(280, 15, (3, 4, 5))
    x[rng.random(x.shape) < 0.2] = nan
    lat = np.linspace(-60, 60, 4)
    data = xr.DataArray(
        x,
        dims=("time", "lat", "lon"),
        coords={"time": [0, 1, 2], "lat": lat, "lon": np.arange(5) * 72.0},
    )
    weights = np.cos(np.deg2rad(data.lat))
    return data, weights


# --- basic definition ---------------------------------------------------------


def test_hand_computed(backend):
    result = backend(da([1.0, 2.0, 4.0])).weighted(da([1.0, 1.0, 2.0])).mean()
    assert_allclose(result, 11 / 4)


@pytest.mark.parametrize("factor", [1.0, 0.5, 1e-12, 1e12, -3.0])
def test_invariant_to_scaling_weights(factor):
    x, w = da([1.0, 5.0, nan, 9.0]), da([1.0, 2.0, 3.0, 4.0])
    assert_allclose(x.weighted(w * factor).mean(), 47 / 7)


def test_equal_weights_match_unweighted_mean(grid):
    data, _ = grid
    result = data.weighted(xr.ones_like(data)).mean("time")
    xr_assert_allclose(result, data.mean("time"))


# --- dimensions, broadcasting, alignment --------------------------------------


@pytest.mark.parametrize(
    "dim, axis",
    [
        (None, (0, 1, 2)),
        (..., (0, 1, 2)),
        ("lat", 1),
        ("lon", 2),
        (["lat", "lon"], (1, 2)),
        (("time", "lat"), (0, 1)),
    ],
)
def test_latitude_weighting(grid, backend, dim, axis):
    data, weights = grid
    expected = reference(data.values, weights.values[None, :, None], axis=axis)
    result = backend(data).weighted(weights).mean(dim)
    assert_allclose(result.values, expected)


def test_weights_dimension_order_is_irrelevant(grid):
    data, weights = grid
    full = weights.broadcast_like(data)
    expected = data.weighted(full).mean("lat")
    result = data.weighted(full.transpose("lon", "lat", "time")).mean("lat")
    xr_assert_allclose(result.transpose(*expected.dims), expected)


def test_weights_with_extra_dimension():
    x = da([1.0, 3.0, nan])
    w = da([[1.0, 1.0, 5.0], [3.0, 1.0, 5.0]], dims=("scheme", "x"))
    assert_allclose(x.weighted(w).mean("x"), [2.0, 1.5])
    assert_allclose(x.weighted(w).mean(), 10 / 6)


def test_reducing_over_dimension_only_in_weights():
    x = da([2.0, nan])
    w = da([[1.0, 3.0], [1.0, 1.0]], dims=("x", "y"))
    assert_allclose(x.weighted(w).mean("y"), [2.0, nan])


def test_weights_are_matched_by_label_not_position():
    x = da([1.0, 2.0, 3.0], coords={"x": ["a", "b", "c"]})
    w = da([3.0, 1.0, 2.0], coords={"x": ["c", "a", "b"]})
    assert_allclose(x.weighted(w).mean(), (1 + 4 + 9) / 6)


def test_partially_overlapping_labels_use_intersection():
    x = da([100.0, 2.0, 4.0], coords={"x": [0, 1, 2]})
    w = da([1.0, 3.0, 100.0], coords={"x": [1, 2, 3]})
    assert_allclose(x.weighted(w).mean(), 3.5)


def test_unknown_dimension_raises():
    with pytest.raises(ValueError, match="not found"):
        da([1.0]).weighted(da([1.0])).mean("nope")


# --- missing values and zero weights ------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_removed_from_numerator_and_denominator(backend, skipna):
    x = backend(da([1.0, nan, 3.0]))
    result = x.weighted(da([1.0, 10.0, 3.0])).mean(skipna=skipna)
    assert_allclose(result, 2.5)


def test_skipna_false_propagates_nan(backend):
    x = backend(da([[1.0, nan], [1.0, 3.0]], dims=("y", "x")))
    result = x.weighted(da([1.0, 1.0])).mean("x", skipna=False)
    assert_allclose(result, [nan, 2.0])


@pytest.mark.parametrize(
    "x, w",
    [
        ([nan, nan], [1.0, 2.0]),
        ([1.0, 2.0], [0.0, 0.0]),
        ([1.0, 2.0], [1.0, -1.0]),
        ([nan, 2.0], [1.0, 0.0]),
        ([], []),
    ],
    ids=["all-nan", "zero-weights", "cancelling", "only-zero-weight-left", "empty"],
)
def test_zero_total_weight_is_nan(backend, x, w):
    result = backend(da(x, "f8")).weighted(da(w, "f8")).mean()
    assert np.isnan(result.values)


def test_zero_weight_excludes_value():
    assert_allclose(da([1e30, 2.0]).weighted(da([0.0, 1.0])).mean(), 2.0)


def test_infinite_value_with_positive_weight():
    assert da([np.inf, 1.0]).weighted(da([1.0, 1.0])).mean() == np.inf


@pytest.mark.parametrize("on_dask", [False, True])
def test_nan_weights_are_rejected(on_dask):
    w = da([1.0, nan])
    if on_dask:
        pytest.importorskip("dask")
        w = w.chunk(1)
    with pytest.raises(ValueError, match="missing values"):
        da([1.0, 2.0]).weighted(w).mean().compute()


# --- dtypes -------------------------------------------------------------------

DTYPES = ["i1", "u1", "i2", "u2", "i4", "i8", "f4", "f8"]


@pytest.mark.parametrize("wdtype", DTYPES + ["?"])
@pytest.mark.parametrize("xdtype", DTYPES)
def test_dtype_combinations_small_values(xdtype, wdtype):
    # nothing here comes close to the limits of any dtype
    x = da([1, 2, 6], xdtype)
    w = da([1, 1, 1], wdtype)
    assert_allclose(x.weighted(w).mean(), 3.0, rtol=1e-6)


@pytest.mark.parametrize(
    "xdtype, values, wdtype, weights",
    [
        # 8/16-bit imagery or packed data, averaged inside a boolean mask
        ("u1", [200, 200], "?", [True, True]),
        ("i2", [30000, 30000], "?", [True, True]),
        # same dtypes with integer counts as weights
        ("u1", [100, 200], "u1", [2, 2]),
        ("i2", [30000, 30000], "i2", [2, 2]),
        # e.g. incomes weighted by population counts
        ("i4", [100_000, 100_000], "i4", [100_000, 100_000]),
    ],
    ids=["u1-mask", "i2-mask", "u1-counts", "i2-counts", "i4-counts"],
)
def test_integer_data_does_not_overflow(xdtype, values, wdtype, weights):
    result = da(values, xdtype).weighted(da(weights, wdtype)).mean()
    assert_allclose(result, np.mean(values))


@pytest.mark.parametrize(
    "wdtype, weight", [("i1", 100), ("u1", 200), ("i2", 30000)]
)
def test_sum_of_small_integer_weights_does_not_overflow(wdtype, weight):
    x = da([1.0, 3.0])
    w = da([weight, weight], wdtype)
    assert_allclose(x.weighted(w).mean(), 2.0)


def test_boolean_data_boolean_weights(backend):
    # fraction of True values inside a mask
    x = backend(da([True, False, True, True]))
    w = da([True, True, True, False])
    assert_allclose(x.weighted(w).mean(), 2 / 3)


def test_boolean_data_float_weights():
    x = da([True, False, True])
    assert_allclose(x.weighted(da([1.0, 2.0, 1.0])).mean(), 0.5)


def test_object_data_with_nan():
    x = da([1, nan, 3], object)
    assert_allclose(float(x.weighted(da([1.0, 1.0, 3.0])).mean()), 2.5)


def test_complex_data():
    x = da([1 + 1j, 3 - 1j, complex(nan, 0)])
    assert_allclose(x.weighted(da([1.0, 3.0, 5.0])).mean(), 2.5 - 0.5j)


@pytest.mark.parametrize("size", [1_000, 10_000_000])
def test_float32_accuracy(size):
    # e.g. temperatures in kelvin stored as float32, with float32 weights
    # rtol=5e-6 is about 1.5 mK at this magnitude; this is a chosen tolerance.
    value = np.float32(300.1)
    x = da(np.full(size, value))
    w = da(np.ones(size, "f4"))
    assert_allclose(x.weighted(w).mean(), value, rtol=5e-6)


# --- metadata -----------------------------------------------------------------


def test_coords_name_and_attrs(grid):
    data, weights = grid
    data = data.rename("t2m").assign_attrs(units="K")
    weights = weights.assign_attrs(units="1")
    result = data.weighted(weights).mean("lat", keep_attrs=True)
    assert result.name == "t2m"
    assert result.attrs == {"units": "K"}
    assert result.dims == ("time", "lon")
    assert_allclose(result.lon, data.lon)
    assert data.weighted(weights).mean("lat", keep_attrs=False).attrs == {}


def test_inputs_are_not_modified():
    x, w = da([1.0, nan]), da([1.0, 2.0])
    x0, w0 = x.copy(), w.copy()
    x.weighted(w).mean()
    xr.testing.assert_identical(x, x0)
    xr.testing.assert_identical(w, w0)


# --- property based -----------------------------------------------------------

shapes = hnp.array_shapes(min_dims=2, max_dims=2, min_side=1, max_side=6)
values = st.one_of(st.just(nan), st.floats(-1e6, 1e6))
positive = st.one_of(st.just(0.0), st.floats(1e-3, 1e3))


@settings(deadline=None, max_examples=200)
@given(data=st.data(), shape=shapes, axis=st.sampled_from([0, 1, None]))
def test_matches_definition_and_stays_in_range(data, shape, axis):
    x = data.draw(hnp.arrays("f8", shape, elements=values))
    w = data.draw(hnp.arrays("f8", shape, elements=positive))
    dim = None if axis is None else f"d{axis}"
    dims = ("d0", "d1")
    result = da(x, dims=dims).weighted(da(w, dims=dims)).mean(dim).values

    assert_allclose(result, reference(x, w, axis=axis), rtol=1e-10, atol=1e-8)

    # a mean with non-negative weights lies between the contributing extremes
    used = np.where((w > 0) & ~np.isnan(x), x, nan)
    low = np.fmin.reduce(used, axis=axis)
    high = np.fmax.reduce(used, axis=axis)
    ok = ~np.isnan(result)
    assert np.all(result[ok] >= (low - 1e-8)[ok])
    assert np.all(result[ok] <= (high + 1e-8)[ok])
