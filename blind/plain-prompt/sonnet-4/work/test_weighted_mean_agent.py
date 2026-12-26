"""Tests for ``DataArray.weighted(weights).mean(...)``."""

import numpy as np
import pytest
import xarray as xr
from numpy.testing import assert_allclose as np_assert_allclose
from xarray import DataArray
from xarray.testing import assert_allclose, assert_equal

nan = np.nan


def da(values, dims="a", **kwargs):
    return DataArray(np.asarray(values), dims=dims, **kwargs)


@pytest.fixture
def data():
    values = np.random.default_rng(0).normal(size=(3, 4, 5))
    values[0, 1, 2] = values[2, :, 0] = values[1, 3, :] = nan
    return DataArray(
        values,
        dims=("x", "y", "z"),
        coords={"x": [1, 2, 3], "y": list("abcd"), "label": ("x", list("pqr"))},
    )


def reference_mean(data, weights, axis, skipna):
    """Independent NumPy implementation; arrays must already be broadcastable."""
    d, w = np.broadcast_arrays(data, weights)
    valid = ~np.isnan(d)
    numerator = np.sum(np.where(valid, d, 0) * w, axis=axis)
    denominator = np.sum(np.where(valid, w, 0), axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        result = np.where(denominator != 0, numerator / denominator, nan)
    if not skipna:
        result = np.where((~valid).any(axis=axis), nan, result)
    return result


# --- values -----------------------------------------------------------------


@pytest.mark.parametrize(
    "values, weights, expected",
    [
        ([1, 2], [1, 3], 1.75),
        ([1, 2], [0.25, 0.75], 1.75),
        ([1, 2], [10, 30], 1.75),  # weights need not be normalised
        ([1, 2], [-1, -3], 1.75),
        ([1, 2], [-1, 2], 3.0),  # negative weights may extrapolate
        ([1, 100], [1, 0], 1.0),
        ([7], [5], 7.0),
    ],
)
def test_known_values(values, weights, expected):
    assert_allclose(da(values).weighted(da(weights)).mean(), DataArray(expected))


@pytest.mark.parametrize("skipna", [None, True, False])
@pytest.mark.parametrize(
    "dim, axis",
    [
        ("x", 0),
        ("y", 1),
        ("z", 2),
        (["x", "z"], (0, 2)),
        (("y", "x"), (0, 1)),
        (None, (0, 1, 2)),
        (..., (0, 1, 2)),
    ],
)
def test_against_numpy_reference(data, dim, axis, skipna):
    weights = DataArray(
        np.random.default_rng(1).uniform(0.1, 1, size=data.shape), dims=data.dims
    )
    actual = data.weighted(weights).mean(dim, skipna=skipna)
    expected = reference_mean(data.values, weights.values, axis, skipna is not False)
    np_assert_allclose(actual.values, expected)
    assert actual.dims == tuple(d for i, d in enumerate(data.dims) if i not in np.atleast_1d(axis))


@pytest.mark.parametrize("dim", ["x", "y", ["x", "y"], None])
def test_equal_weights_match_unweighted_mean(data, dim):
    actual = data.weighted(xr.full_like(data, 2.5)).mean(dim)
    assert_allclose(actual, data.mean(dim))


# --- missing values and zero weight sums ------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_is_removed_from_numerator_and_denominator(skipna):
    actual = da([nan, 2, 4]).weighted(da([10, 1, 3])).mean(skipna=skipna)
    assert_allclose(actual, DataArray(3.5))


@pytest.mark.parametrize("weight", [0, 1])
def test_skipna_false_propagates_nan_even_with_zero_weight(weight):
    actual = da([nan, 2]).weighted(da([weight, 1])).mean(skipna=False)
    assert np.isnan(actual)


@pytest.mark.parametrize(
    "values, weights",
    [
        ([1, 2], [0, 0]),
        ([1, 2], [-1, 1]),
        ([nan, nan], [1, 1]),
        ([nan, 2], [1, 0]),  # only valid value has no weight
        ([], []),
    ],
)
def test_zero_sum_of_weights_gives_nan(values, weights):
    values, weights = da(np.array(values, float)), da(np.array(weights, float))
    assert np.isnan(values.weighted(weights).mean())


def test_zero_weight_sum_only_affects_its_own_slice():
    values = da([[1, 2], [3, 4]], dims=("x", "y"))
    weights = da([[0, 0], [1, 1]], dims=("x", "y"))
    assert_allclose(values.weighted(weights).mean("y"), da([nan, 3.5], dims="x"))


def test_infinite_values():
    assert da([np.inf, 1]).weighted(da([1, 1])).mean() == np.inf
    # IEEE: inf * 0 is nan, so a zero weight does not exclude an infinity
    assert np.isnan(da([np.inf, 1]).weighted(da([0, 1])).mean())


@pytest.mark.parametrize("weights", [[nan, 1], [None, 1]])
def test_missing_weights_raise(weights):
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da([1, 2]).weighted(da(weights))


# --- broadcasting and alignment ---------------------------------------------


@pytest.mark.parametrize("dim", ["x", "y", None])
def test_lower_dimensional_weights_are_broadcast(data, dim):
    weights = DataArray([1.0, 2, 3, 4], dims="y", coords={"y": data.y})
    full = weights.broadcast_like(data)
    assert_allclose(
        data.weighted(weights).mean(dim),
        data.weighted(full).mean(dim),
        check_dim_order=False,
    )


def test_weights_with_extra_dimension():
    values = da([1, 3])
    weights = da([[1, 0], [1, 1]], dims=("a", "b"))
    assert_allclose(values.weighted(weights).mean("a"), da([2, 3], dims="b"))
    assert_allclose(values.weighted(weights).mean("b"), da([1, 3]))
    assert_allclose(values.weighted(weights).mean(), DataArray(7 / 3))


def test_dimension_order_of_weights_is_irrelevant(data):
    weights = xr.ones_like(data).cumsum("y")
    assert_allclose(
        data.weighted(weights).mean("y"),
        data.weighted(weights.transpose("z", "y", "x")).mean("y"),
        check_dim_order=False,
    )


def test_coordinates_are_inner_joined():
    values = da([1, 2, 3], coords={"a": [0, 1, 2]})
    weights = da([3, 1, 100], coords={"a": [1, 2, 3]})
    assert_allclose(values.weighted(weights).mean(), DataArray(2.25))


def test_coordinates_are_matched_by_label_not_position():
    values = da([1, 2], coords={"a": [0, 1]})
    weights = da([3, 1], coords={"a": [1, 0]})
    assert_allclose(values.weighted(weights).mean(), DataArray(1.75))


def test_coordinates_on_kept_dimensions_survive(data):
    result = data.weighted(xr.ones_like(data)).mean("y")
    assert_equal(result.x, data.x)
    assert_equal(result.label, data.label)
    assert "y" not in result.coords


def test_inputs_are_not_modified(data):
    weights = xr.ones_like(data)
    data_before, weights_before = data.copy(deep=True), weights.copy(deep=True)
    data.weighted(weights).mean("x")
    assert_equal(data, data_before)
    assert_equal(weights, weights_before)


# --- dtypes -----------------------------------------------------------------


@pytest.mark.parametrize("data_dtype", ["bool", "int32", "int64", "float32", "float64"])
@pytest.mark.parametrize("weight_dtype", ["bool", "int32", "int64", "float32", "float64"])
def test_dtype_combinations(data_dtype, weight_dtype):
    values = da(np.array([1, 0, 1], dtype=data_dtype))
    weights = da(np.array([1, 1, 0], dtype=weight_dtype))
    result = values.weighted(weights).mean()
    assert result.dtype.kind == "f"
    assert_allclose(result, DataArray(0.5))


def test_boolean_weights_count_every_true():
    actual = da([1, 2, 6]).weighted(da([True, True, True])).mean()
    assert_allclose(actual, DataArray(3.0))


def test_small_integer_data_does_not_overflow():
    values = da(np.array([100, 100], dtype="int8"))
    assert values.weighted(da([1.0, 1.0])).mean() == 100


@pytest.mark.xfail(
    strict=True,
    reason="BUG: sum of small-integer weights overflows in the weights' dtype",
)
@pytest.mark.parametrize(
    "dtype, weight", [("int8", 100), ("uint8", 128)]
)
def test_small_integer_weights_do_not_overflow(dtype, weight):
    weights = da(np.array([weight, weight], dtype=dtype))
    assert_allclose(da([1.0, 3.0]).weighted(weights).mean(), DataArray(2.0))


@pytest.mark.parametrize("skipna", [None, True])
def test_complex_data_skips_nan(skipna):
    actual = da([1 + 2j, 3 + 4j, nan]).weighted(da([1, 3, 5])).mean(skipna=skipna)
    assert_allclose(actual, DataArray(2.5 + 3.5j))


def test_object_data_skips_nan_by_default():
    values = da(np.array([1, 3, nan], dtype=object))
    assert float(values.weighted(da([1, 3, 5])).mean()) == 2.5


@pytest.mark.parametrize("dtype", ["datetime64[s]", "timedelta64[s]"])
def test_time_data_is_unsupported(dtype):
    values = da(np.array([1, 3], dtype=dtype))
    with pytest.raises(TypeError):
        values.weighted(da([1, 1])).mean()


# --- metadata ---------------------------------------------------------------


@pytest.mark.parametrize("keep_attrs", [True, False])
def test_keep_attrs(keep_attrs):
    values = da([1, 2], attrs={"units": "K"})
    weights = da([1, 1], attrs={"weight": "w"})
    result = values.weighted(weights).mean(keep_attrs=keep_attrs)
    assert result.attrs == ({"units": "K"} if keep_attrs else {})


@pytest.mark.parametrize("option", [True, False])
def test_keep_attrs_global_option(option):
    values = da([1, 2], attrs={"units": "K"})
    with xr.set_options(keep_attrs=option):
        result = values.weighted(da([1, 1])).mean()
    assert result.attrs == ({"units": "K"} if option else {})


def test_name_is_preserved():
    assert da([1, 2], name="t").weighted(da([1, 1])).mean().name == "t"


# --- argument validation ----------------------------------------------------


@pytest.mark.parametrize("dim", ["nope", ["a", "nope"]])
def test_unknown_dimension_raises(dim):
    with pytest.raises(ValueError, match="not found"):
        da([1, 2]).weighted(da([1, 1])).mean(dim)


@pytest.mark.parametrize("weights", [[1, 1], np.array([1, 1])])
def test_non_dataarray_weights_raise(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        da([1, 2]).weighted(weights)


def test_skipna_is_keyword_only():
    with pytest.raises(TypeError):
        da([1, 2]).weighted(da([1, 1])).mean("a", True)
