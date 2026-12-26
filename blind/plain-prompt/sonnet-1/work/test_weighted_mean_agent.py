"""Tests for ``DataArray.weighted(weights).mean(...)``.

Tests marked ``xfail(strict=True)`` assert the mathematically correct result for
cases where the current implementation returns something else.
"""

import numpy as np
import pytest
import xarray as xr
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra import numpy as hnp
from xarray import DataArray
from xarray.testing import assert_allclose, assert_equal, assert_identical

nan = np.nan
inf = np.inf


def wmean(data, weights, **kwargs):
    """Weighted mean of two 1D sequences along dimension "a"."""
    return DataArray(data, dims="a").weighted(DataArray(weights, dims="a")).mean(**kwargs)


@pytest.fixture
def da():
    return DataArray(
        [[1.0, 2.0, nan], [4.0, nan, nan], [7.0, 8.0, nan]],
        dims=("a", "b"),
        coords={"a": [0, 1, 2], "b": [10, 20, 30], "label": ("a", list("xyz"))},
        name="values",
        attrs={"units": "m"},
    )


@pytest.fixture
def weights():
    return DataArray(
        [1.0, 2.0, 3.0],
        dims="a",
        coords={"a": [0, 1, 2]},
        name="w",
        attrs={"weight_attr": 1},
    )


# Values


@pytest.mark.parametrize(
    "data, w, expected",
    [
        ([1.0, 2.0], [1.0, 3.0], 1.75),
        ([1.0, 2.0, 6.0], [1.0, 1.0, 1.0], 3.0),
        ([1.0, 2.0, 6.0], [0.0, 1.0, 0.0], 2.0),
        ([1.0, 2.0], [-1.0, 3.0], 2.5),
        ([1.0, 2.0], [-1.0, -3.0], 1.75),
        ([5.0], [0.1], 5.0),
    ],
)
def test_values(data, w, expected):
    assert_allclose(wmean(data, w), DataArray(expected))


@pytest.mark.parametrize("scale", [1e-100, 0.5, 7.0, 1e100, -1.0])
def test_invariant_to_weight_scale(scale):
    data, w = [1.0, 4.0, 10.0], np.array([1.0, 2.0, 3.0])
    assert_allclose(wmean(data, w * scale), wmean(data, w))


@pytest.mark.parametrize("w", [[0.0, 0.0], [1.0, -1.0]])
@pytest.mark.parametrize("skipna", [None, True, False])
def test_zero_sum_of_weights_is_nan(w, skipna):
    assert np.isnan(wmean([1.0, 2.0], w, skipna=skipna))


def test_empty_is_nan():
    empty = np.array([], dtype=float)
    assert np.isnan(wmean(empty, empty))


def test_scalar():
    actual = DataArray(5.0).weighted(DataArray(2.0)).mean()
    assert_equal(actual, DataArray(5.0))


# Missing and infinite values


@pytest.mark.parametrize("skipna", [None, True])
def test_skipna_drops_value_and_its_weight(skipna):
    actual = wmean([1.0, nan, 4.0], [1.0, 100.0, 2.0], skipna=skipna)
    assert_allclose(actual, DataArray(3.0))


@pytest.mark.parametrize("w", [[1.0, 1.0], [1.0, 0.0]])
def test_skipna_false_propagates_nan_even_with_zero_weight(w):
    assert np.isnan(wmean([1.0, nan], w, skipna=False))


@pytest.mark.parametrize("skipna", [None, True, False])
def test_all_nan_is_nan(skipna):
    assert np.isnan(wmean([nan, nan], [1.0, 2.0], skipna=skipna))


def test_only_valid_values_have_zero_weight():
    assert np.isnan(wmean([1.0, nan], [0.0, 1.0]))


@pytest.mark.parametrize(
    "data, w, expected",
    [
        ([1.0, inf], [1.0, 1.0], inf),
        ([1.0, -inf], [1.0, 1.0], -inf),
        ([inf, -inf], [1.0, 1.0], nan),
        # IEEE arithmetic (0 * inf), same as np.average
        ([1.0, inf], [1.0, 0.0], nan),
        ([1.0, 2.0], [inf, 1.0], nan),
    ],
)
def test_infinities(data, w, expected):
    np.testing.assert_equal(wmean(data, w).item(), expected)


@pytest.mark.parametrize("bad", [[1.0, nan], np.array([1.0, None], dtype=object)])
def test_missing_weights_raise(bad):
    with pytest.raises(ValueError, match="cannot contain missing values"):
        wmean([1.0, 2.0], bad)


@pytest.mark.parametrize("bad", [[1.0, 2.0], np.array([1.0, 2.0]), 1.0, None])
def test_weights_must_be_dataarray(bad):
    with pytest.raises(ValueError, match="must be a DataArray"):
        DataArray([1.0, 2.0], dims="a").weighted(bad)


# Dimensions and coordinates


# (1*1 + 1*2 + 2*4 + 3*7 + 3*8) / (1 + 1 + 2 + 3 + 3)
TOTAL = 56 / 10


@pytest.mark.parametrize(
    "dim, dims, expected",
    [
        ("a", ("b",), [30 / 6, 26 / 4, nan]),
        ("b", ("a",), [1.5, 4.0, 7.5]),
        (None, (), TOTAL),
        (..., (), TOTAL),
        (["a", "b"], (), TOTAL),
        (("b", "a"), (), TOTAL),
    ],
)
def test_dim(da, weights, dim, dims, expected):
    actual = da.weighted(weights).mean(dim)
    assert actual.dims == dims
    np.testing.assert_allclose(actual.values, expected)


@pytest.mark.parametrize("dim", [(), []])
def test_empty_dim_reduces_nothing(da, weights, dim):
    actual = da.weighted(weights).mean(dim)
    np.testing.assert_array_equal(actual.values, da.values)


@pytest.mark.parametrize("dim", ["z", ["a", "z"]])
def test_unknown_dim_raises(da, weights, dim):
    with pytest.raises(ValueError, match="not found"):
        da.weighted(weights).mean(dim)


def test_coords_and_name(da, weights):
    actual = da.weighted(weights).mean("b")
    assert actual.name == "values"
    assert set(actual.coords) == {"a", "label"}

    actual = da.weighted(weights).mean("a")
    assert set(actual.coords) == {"b"}
    np.testing.assert_array_equal(actual["b"], [10, 20, 30])


def test_multidimensional_weights(da):
    w = da.fillna(0) + 1
    actual = da.weighted(w).mean("b")
    expected = (da * w).sum("b") / w.where(da.notnull()).sum("b")
    assert_allclose(actual, expected.assign_attrs(da.attrs))


def test_weights_with_extra_dim():
    data = DataArray([1.0, 3.0], dims="a")
    w = DataArray([[1.0, 1.0], [0.0, 1.0]], dims=("k", "a"))
    assert_allclose(data.weighted(w).mean("a"), DataArray([2.0, 3.0], dims="k"))
    assert_allclose(data.weighted(w).mean(), DataArray(7 / 3))
    # reducing over a dimension that only the weights have
    assert_allclose(data.weighted(w).mean("k"), data)


def test_weights_lacking_a_data_dim(da, weights):
    # "b" is not in the weights, so reducing it is an unweighted mean
    assert_allclose(da.weighted(weights).mean("b"), da.mean("b", keep_attrs=True))


def test_transposed_inputs_give_same_result(da):
    w = da.fillna(0) + 1
    assert_allclose(
        da.weighted(w.transpose()).mean("a"), da.weighted(w).mean("a")
    )


@pytest.mark.parametrize("join", ["inner", "outer", "left", "right"])
def test_alignment_uses_overlap(join):
    data = DataArray([100.0, 2.0, 4.0], dims="a", coords={"a": [0, 1, 2]})
    w = DataArray([1.0, 3.0, 100.0], dims="a", coords={"a": [1, 2, 3]})
    with xr.set_options(arithmetic_join=join):
        assert_allclose(data.weighted(w).mean("a"), DataArray(3.5))


def test_alignment_exact_raises():
    data = DataArray([1.0, 2.0], dims="a", coords={"a": [0, 1]})
    w = DataArray([1.0, 2.0], dims="a", coords={"a": [1, 2]})
    with xr.set_options(arithmetic_join="exact"), pytest.raises(xr.AlignmentError):
        data.weighted(w).mean()


def test_no_overlap_is_nan():
    data = DataArray([1.0], dims="a", coords={"a": [0]})
    w = DataArray([1.0], dims="a", coords={"a": [1]})
    assert np.isnan(data.weighted(w).mean())


def test_size_mismatch_without_coords_raises():
    with pytest.raises(ValueError):
        wmean([1.0, 2.0], [1.0, 2.0, 3.0])


def test_inputs_not_modified(da, weights):
    da_before, w_before = da.copy(deep=True), weights.copy(deep=True)
    da.weighted(weights).mean("a")
    assert_identical(da, da_before)
    assert_identical(weights, w_before)


# Attributes


def test_keep_attrs_true(da, weights):
    assert da.weighted(weights).mean("a", keep_attrs=True).attrs == da.attrs


def test_keep_attrs_false(da, weights):
    da["b"].attrs = {"coord_attr": 1}
    actual = da.weighted(weights).mean("a", keep_attrs=False)
    assert actual.attrs == {}
    assert actual["b"].attrs == {}


def test_keep_attrs_default(da, weights):
    # Current behaviour: attrs are kept by default, although the docstring
    # says "If False (default)".
    assert da.weighted(weights).mean("a").attrs == da.attrs


def test_weight_attrs_not_propagated(weights):
    data = DataArray([1.0, 2.0, 3.0], dims="a")
    assert data.weighted(weights).mean().attrs == {}


# Dtypes


@pytest.mark.parametrize(
    "data, w, expected",
    [
        ([1, 2], [1, 3], 1.75),
        ([1, 2], [1.0, 3.0], 1.75),
        ([True, False, True], [1, 1, 1], 2 / 3),
        ([1.0, 2.0, 6.0], [True, True, False], 1.5),
        (np.array([1.0, nan], dtype=object), [1, 1], 1.0),
        ([1 + 2j, 3 + 4j], [1, 3], 2.5 + 3.5j),
        ([1 + 2j, nan], [1, 3], 1 + 2j),
    ],
)
def test_dtypes(data, w, expected):
    np.testing.assert_allclose(wmean(data, w).item(), expected)


def test_float32_is_preserved():
    ones = np.ones(2, dtype=np.float32)
    assert wmean(ones, ones).dtype == np.float32


@pytest.mark.parametrize(
    "data",
    [
        np.array([1, 3], dtype="timedelta64[s]"),
        np.array([1, 3], dtype="datetime64[s]"),
        np.array(["a", "b"]),
    ],
    ids=["timedelta", "datetime", "str"],
)
def test_unsupported_dtypes_raise(data):
    # Pins current behaviour: these types are rejected, not silently converted.
    with pytest.raises(TypeError):
        wmean(data, [1, 1])


@pytest.mark.xfail(
    strict=True,
    reason="BUG: boolean data with boolean weights: the weighted sum is a logical "
    "OR of ANDs, so the numerator is at most 1",
)
def test_bool_data_bool_weights():
    assert wmean([True, True], [True, True]).item() == 1.0


@pytest.mark.xfail(
    strict=True, reason="BUG: 8-bit integer weights wrap around when summed"
)
@pytest.mark.parametrize("dtype, value", [(np.int8, 100), (np.uint8, 200)])
def test_small_int_weights_do_not_overflow(dtype, value):
    w = np.array([value, value], dtype=dtype)
    assert wmean([1.0, 2.0], w).item() == 1.5


@pytest.mark.xfail(
    strict=True, reason="BUG: int8 data times int8 weights overflows in the dot product"
)
def test_small_int_data_and_weights_do_not_overflow():
    data = np.array([100, 100], dtype=np.int8)
    w = np.array([2, 2], dtype=np.int8)
    assert wmean(data, w).item() == 100.0


# Property-based comparison with numpy


@st.composite
def data_and_weights(draw):
    shape = draw(hnp.array_shapes(min_dims=2, max_dims=2, max_side=5))
    values = st.floats(-1e6, 1e6)
    data = draw(hnp.arrays(float, shape, elements=values | st.just(nan)))
    # strictly positive weights avoid cancellation in the denominator
    w = draw(hnp.arrays(float, shape, elements=st.floats(1e-3, 1e3)))
    return data, w


@settings(deadline=None, derandomize=True)
@given(data_and_weights())
def test_matches_numpy_average(arrays):
    data, w = arrays
    actual = DataArray(data, dims=("a", "b")).weighted(
        DataArray(w, dims=("a", "b"))
    ).mean("b")

    expected = []
    for row, row_w in zip(data, w, strict=True):
        valid = ~np.isnan(row)
        expected.append(
            np.average(row[valid], weights=row_w[valid]) if valid.any() else nan
        )

    np.testing.assert_allclose(actual.values, expected, rtol=1e-10, atol=1e-8)


# Dask


@pytest.mark.parametrize("dim", ["a", "b", None])
@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize("chunk_data, chunk_weights", [(True, False), (False, True), (True, True)])
def test_dask_matches_numpy(da, weights, dim, skipna, chunk_data, chunk_weights):
    pytest.importorskip("dask")
    expected = da.weighted(weights).mean(dim, skipna=skipna)
    data = da.chunk({"a": 2, "b": 2}) if chunk_data else da
    w = weights.chunk({"a": 2}) if chunk_weights else weights

    actual = data.weighted(w).mean(dim, skipna=skipna)

    assert actual.chunks is not None
    assert_allclose(actual.compute(), expected)


def test_dask_missing_weights_raise_on_compute():
    pytest.importorskip("dask")
    w = DataArray([1.0, nan], dims="a").chunk({"a": 1})
    result = DataArray([1.0, 2.0], dims="a").weighted(w).mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()
