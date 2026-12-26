"""Tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are worked out by hand or with plain NumPy, never with other
xarray weighted operations. Tests marked ``xfail(strict=True)`` assert the
mathematically correct result and document current defects.
"""

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra import numpy as hnp

import xarray as xr
from xarray import DataArray
from xarray.testing import assert_allclose, assert_identical

nan = np.nan


def da(values, dims="x", **kwargs):
    return DataArray(values, dims=dims, **kwargs)


def reference_mean(data, weights, axis=None, skipna=True):
    """Weighted mean in plain NumPy. NaN data never counts towards the weights."""
    data, weights = np.broadcast_arrays(np.asarray(data, float), weights)
    valid = ~np.isnan(data)
    values = np.where(valid, data, 0.0) if skipna else data
    total = np.sum(np.where(valid, weights, 0), axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        result = np.sum(values * weights, axis=axis) / total
    return np.where(total != 0, result, nan)


@pytest.fixture
def data2d():
    return da(
        [[1.0, 2.0, 3.0], [4.0, nan, 6.0]],
        dims=("a", "b"),
        coords={"a": [10, 20], "b": ["p", "q", "r"]},
    )


@pytest.fixture
def weights2d(data2d):
    return da([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]], data2d.dims, coords=data2d.coords)


# Basic values


@pytest.mark.parametrize(
    "data, weights, expected",
    [
        ([1.0, 2.0], [1, 1], 1.5),
        ([1.0, 2.0], [1, 3], 1.75),
        ([1.0, 2.0], [10, 30], 1.75),
        ([1.0, 2.0], [0.25, 0.75], 1.75),
        ([1.0, 2.0], [0, 5], 2.0),
        ([1.0, 2.0], [-1, -3], 1.75),
        # negative weights are accepted and may extrapolate
        ([1.0, 2.0], [-1, 3], 2.5),
        ([7.0], [0.001], 7.0),
    ],
)
def test_known_values(data, weights, expected):
    assert_allclose(da(data).weighted(da(weights)).mean(), DataArray(expected))


@pytest.mark.parametrize("weights", [[0, 0], [-1, 1]])
@pytest.mark.parametrize("skipna", [True, False, None])
def test_zero_total_weight_is_nan(weights, skipna):
    result = da([1.0, 2.0]).weighted(da(weights)).mean(skipna=skipna)
    assert_identical(result, DataArray(nan))


def test_zero_total_weight_only_affects_its_slice():
    data = da([[1.0, 2.0], [3.0, 4.0]], ("a", "b"))
    weights = da([[0, 0], [1, 1]], ("a", "b"))
    assert_identical(data.weighted(weights).mean("b"), da([nan, 3.5], "a"))


def test_empty_is_nan():
    empty = da(np.array([], dtype=float))
    assert_identical(empty.weighted(empty).mean(), DataArray(nan))


def test_scalar_data_and_vector_weights():
    result = DataArray(5.0).weighted(da([1, 2])).mean()
    assert_allclose(result, DataArray(5.0))


# Missing and non-finite values


@pytest.mark.parametrize("skipna", [True, None])
def test_nan_is_skipped_along_with_its_weight(skipna):
    result = da([1.0, nan, 3.0]).weighted(da([1, 100, 3])).mean(skipna=skipna)
    assert_allclose(result, DataArray(2.5))


@pytest.mark.parametrize("nan_weight", [0, 1])
def test_skipna_false_propagates_nan(nan_weight):
    # as with np.average, a NaN with zero weight still propagates
    weights = da([nan_weight, 1])
    result = da([nan, 1.0]).weighted(weights).mean(skipna=False)
    assert_identical(result, DataArray(nan))


@pytest.mark.parametrize("skipna", [True, False])
def test_all_nan_is_nan(skipna):
    result = da([nan, nan]).weighted(da([1, 2])).mean(skipna=skipna)
    assert_identical(result, DataArray(nan))


def test_nan_left_with_only_zero_weight_is_nan():
    result = da([nan, 2.0]).weighted(da([1, 0])).mean()
    assert_identical(result, DataArray(nan))


@pytest.mark.parametrize(
    "data, expected",
    [([np.inf, 1.0], np.inf), ([-np.inf, 1.0], -np.inf), ([np.inf, -np.inf], nan)],
)
def test_infinite_data(data, expected):
    result = da(data).weighted(da([1, 1])).mean()
    assert_identical(result, DataArray(expected))


@pytest.mark.parametrize("dtype", [float, object])
def test_nan_in_weights_raises(dtype):
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da([1.0, 2.0]).weighted(da(np.array([1.0, nan], dtype=dtype)))


@pytest.mark.parametrize("weights", [[1, 2], np.array([1, 2])])
def test_weights_must_be_dataarray(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        da([1.0, 2.0]).weighted(weights)


# Dimensions and broadcasting


@pytest.mark.parametrize(
    "dim, axis, out_dims",
    [
        ("a", 0, ("b",)),
        ("b", 1, ("a",)),
        (["a"], 0, ("b",)),
        (("a", "b"), None, ()),
        (None, None, ()),
        (..., None, ()),
    ],
)
@pytest.mark.parametrize("skipna", [True, False])
def test_dim(data2d, weights2d, dim, axis, out_dims, skipna):
    result = data2d.weighted(weights2d).mean(dim, skipna=skipna)

    assert result.dims == out_dims
    np.testing.assert_allclose(
        result, reference_mean(data2d, weights2d, axis=axis, skipna=skipna)
    )
    for name in out_dims:
        assert_identical(result[name], data2d[name])


def test_empty_dim_list_reduces_nothing():
    result = da([1.0, nan]).weighted(da([2, 3])).mean(dim=[])
    assert_identical(result, da([1.0, nan]))


def test_weights_with_subset_of_data_dims(data2d):
    weights = da([1, 2, 3], "b", coords={"b": data2d.b})
    result = data2d.weighted(weights).mean("b")
    np.testing.assert_allclose(result, [14 / 6, (4 + 18) / 4])


def test_reduce_dim_absent_from_weights(data2d):
    weights = da([1, 3], "a", coords={"a": data2d.a})
    result = data2d.weighted(weights).mean("b")
    np.testing.assert_allclose(result, [2.0, 5.0])


def test_weights_with_extra_dim():
    data = da([1.0, 2.0])
    weights = da([[1, 1], [1, 3]], ("w", "x"))
    assert_allclose(data.weighted(weights).mean("x"), da([1.5, 1.75], "w"))
    assert_allclose(data.weighted(weights).mean(), DataArray(10 / 6))


def test_reduce_dim_only_in_weights():
    weights = da([[1, 2], [3, 4]], ("x", "y"))
    result = da([1.0, nan]).weighted(weights).mean("y")
    assert_identical(result, da([1.0, nan]))


def test_dimension_order_of_weights_is_irrelevant(data2d, weights2d):
    expected = data2d.weighted(weights2d).mean("a")
    actual = data2d.weighted(weights2d.transpose("b", "a")).mean("a")
    assert_allclose(actual, expected)


@pytest.mark.parametrize("dim", ["z", ["x", "z"]])
def test_unknown_dim_raises(dim):
    with pytest.raises(ValueError, match="not found"):
        da([1.0, 2.0]).weighted(da([1, 2])).mean(dim)


# Alignment


@pytest.mark.parametrize("join", ["inner", "outer", "left", "right"])
def test_partial_overlap_uses_intersection(join):
    data = da([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]})
    weights = da([1, 3, 100], coords={"x": [1, 2, 3]})
    with xr.set_options(arithmetic_join=join):
        result = data.weighted(weights).mean()
    assert_allclose(result, DataArray(2.75))


def test_exact_join_rejects_mismatch():
    data = da([1.0, 2.0], coords={"x": [0, 1]})
    weights = da([1, 1], coords={"x": [1, 2]})
    with xr.set_options(arithmetic_join="exact"), pytest.raises(xr.AlignmentError):
        data.weighted(weights).mean()


def test_alignment_is_by_label_not_position():
    data = da([1.0, 2.0], coords={"x": ["a", "b"]})
    weights = da([3, 1], coords={"x": ["b", "a"]})
    assert_allclose(data.weighted(weights).mean(), DataArray(1.75))


def test_disjoint_coordinates_are_nan():
    data = da([1.0, 2.0], coords={"x": [0, 1]})
    weights = da([1, 1], coords={"x": [2, 3]})
    assert_identical(data.weighted(weights).mean(), DataArray(nan))


# Dtypes


@pytest.mark.parametrize("data_dtype", [int, np.float32, float])
@pytest.mark.parametrize("weight_dtype", [int, np.float32, float])
def test_numeric_dtypes(data_dtype, weight_dtype):
    data = da(np.array([1, 2], dtype=data_dtype))
    weights = da(np.array([1, 3], dtype=weight_dtype))
    result = data.weighted(weights).mean()
    assert result.dtype.kind == "f"
    assert result.item() == pytest.approx(1.75)


def test_bool_weights_with_numeric_data():
    result = da([1, 2, 30]).weighted(da([True, True, False])).mean()
    assert_allclose(result, DataArray(1.5))


def test_bool_data_with_numeric_weights():
    result = da([True, False]).weighted(da([1, 3])).mean()
    assert_allclose(result, DataArray(0.25))


@pytest.mark.parametrize("skipna, expected", [(None, 1 + 2j), (False, nan)])
def test_complex_data(skipna, expected):
    result = da([1 + 2j, nan]).weighted(da([1, 1])).mean(skipna=skipna)
    np.testing.assert_equal(result.values, expected)


def test_object_data_skips_nan_by_default():
    data = da(np.array([1.0, nan, 3.0], dtype=object))
    result = data.weighted(da([1, 1, 3])).mean()
    assert float(result) == pytest.approx(2.5)


@pytest.mark.xfail(
    strict=True,
    reason="bug: bool data dot bool weights stays bool, so the numerator is at most 1",
)
def test_bool_data_with_bool_weights():
    result = da([True, True]).weighted(da([True, True])).mean()
    assert_allclose(result, DataArray(1.0))


@pytest.mark.xfail(
    strict=True,
    reason="bug: small-integer products and sums wrap around in the input dtype",
)
@pytest.mark.parametrize(
    "dtype, value", [(np.uint8, 200), (np.int8, 100), (np.int16, 30_000)]
)
def test_small_integer_dtypes_do_not_overflow(dtype, value):
    data = da(np.array([value, value], dtype=dtype))
    weights = da(np.array([2, 2], dtype=dtype))
    assert data.weighted(weights).mean().item() == pytest.approx(value)


# Metadata and side effects


@pytest.fixture
def labelled():
    return da(
        [1.0, 2.0],
        name="temperature",
        attrs={"units": "K"},
        coords={
            "x": [0, 1],
            "scalar": ((), 7, {"note": "kept"}),
            "along_x": ("x", [5, 6]),
        },
    )


@pytest.mark.parametrize("keep_attrs", [True, False])
def test_keep_attrs(labelled, keep_attrs):
    weights = da([1, 1], attrs={"units": "weights"}, name="w")
    result = labelled.weighted(weights).mean(keep_attrs=keep_attrs)
    assert result.attrs == ({"units": "K"} if keep_attrs else {})
    assert result.scalar.attrs == ({"note": "kept"} if keep_attrs else {})


def test_weight_attrs_do_not_leak():
    weights = da([1, 1], attrs={"units": "weights"})
    assert da([1.0, 2.0]).weighted(weights).mean().attrs == {}


def test_name_and_coords(labelled):
    result = labelled.weighted(da([1, 1])).mean()
    assert result.name == "temperature"
    assert set(result.coords) == {"scalar"}


def test_inputs_are_not_modified(data2d, weights2d):
    data_before, weights_before = data2d.copy(deep=True), weights2d.copy(deep=True)
    data2d.weighted(weights2d).mean("a")
    assert_identical(data2d, data_before)
    assert_identical(weights2d, weights_before)


# Dask


@pytest.mark.parametrize("dim", ["a", "b", None])
@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize("chunked", ["data", "weights", "both"])
def test_dask_matches_numpy_and_stays_lazy(data2d, weights2d, dim, skipna, chunked):
    dask_array = pytest.importorskip("dask.array")
    expected = data2d.weighted(weights2d).mean(dim, skipna=skipna)
    data = data2d.chunk(a=1, b=2) if chunked != "weights" else data2d
    weights = weights2d.chunk(a=1, b=2) if chunked != "data" else weights2d

    result = data.weighted(weights).mean(dim, skipna=skipna)

    assert isinstance(result.data, dask_array.Array)
    assert_allclose(result.compute(), expected)


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask.array")
    weighted = da([1.0, 2.0]).weighted(da([1.0, nan]).chunk(x=1))
    result = weighted.mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()


# Properties


@st.composite
def data_and_weights(draw):
    shape = draw(hnp.array_shapes(min_dims=2, max_dims=2, max_side=5))
    # integer-valued inputs keep the sums exact
    values = st.integers(-1000, 1000).map(float) | st.just(nan)
    data = draw(hnp.arrays(float, shape, elements=values))
    weights = draw(hnp.arrays(int, shape, elements=st.integers(0, 100)))
    return data, weights


@settings(deadline=None, derandomize=True)
@given(data_and_weights(), st.sampled_from([0, 1, None]), st.booleans())
def test_matches_numpy_reference(arrays, axis, skipna):
    data, weights = arrays
    dim = None if axis is None else ("a", "b")[axis]
    result = da(data, ("a", "b")).weighted(da(weights, ("a", "b"))).mean(
        dim, skipna=skipna
    )
    np.testing.assert_allclose(
        result, reference_mean(data, weights, axis=axis, skipna=skipna)
    )
