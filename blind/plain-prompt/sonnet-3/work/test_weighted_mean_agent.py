"""Tests for ``DataArray.weighted(weights).mean(...)``.

Tests marked ``xfail(strict=True)`` document wrong results in the installed
xarray. They will start failing (XPASS) once the behaviour is fixed, at which
point the marker should be removed.
"""

import numpy as np
import pytest
import xarray as xr
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays
from xarray.testing import assert_allclose, assert_equal

DA = xr.DataArray
nan = np.nan


def wmean(data, weights, **kwargs):
    """Weighted mean of two 1-D inputs along dimension ``x``."""
    return DA(data, dims="x").weighted(DA(weights, dims="x")).mean(**kwargs)


@pytest.fixture
def da():
    return DA(
        [[1.0, 2.0, 3.0], [4.0, nan, 6.0]],
        dims=("a", "b"),
        coords={"a": [10, 20], "b": [1, 2, 3], "label": ("a", ["p", "q"])},
        name="values",
    )


@pytest.fixture
def weights():
    return DA([1.0, 2.0, 3.0], dims="b", coords={"b": [1, 2, 3]})


# Basic values


@pytest.mark.parametrize(
    "data, w, expected",
    [
        ([1.0, 2.0, 3.0], [1.0, 1.0, 1.0], 2.0),
        ([1.0, 2.0, 3.0], [3.0, 2.0, 1.0], 10 / 6),
        ([1.0, 2.0, 3.0], [0.0, 1.0, 0.0], 2.0),
        ([1.0, 2.0, 3.0], [0.1, 0.2, 0.7], 2.6),
        ([-1.0, 5.0], [3.0, 1.0], 0.5),
        ([7.0], [0.25], 7.0),
        ([1.0, 2.0], [-1.0, -3.0], 1.75),
        ([1.0, 2.0], [3.0, -1.0], 0.5),
    ],
)
def test_known_values(data, w, expected):
    assert_allclose(wmean(data, w), DA(expected))


# Dimensions


@pytest.mark.parametrize("dim", [None, ..., ("a", "b"), ["b", "a"]])
def test_reduce_all_dims(da, weights, dim):
    # NaN at (a=20, b=2) drops its weight of 2
    expected = DA((1 + 4 + 9 + 4 + 18) / 10, name="values")
    assert_allclose(da.weighted(weights).mean(dim), expected)


def test_reduce_weight_dim(da, weights):
    expected = DA(
        [14 / 6, 22 / 4],
        dims="a",
        coords={"a": [10, 20], "label": ("a", ["p", "q"])},
        name="values",
    )
    assert_allclose(da.weighted(weights).mean("b"), expected)


def test_reduce_dim_without_weights(da, weights):
    expected = DA([2.5, 2.0, 4.5], dims="b", coords={"b": [1, 2, 3]}, name="values")
    assert_allclose(da.weighted(weights).mean("a"), expected)


def test_2d_weights(da):
    w = DA([[1, 0, 1], [2, 5, 0]], dims=("a", "b"), coords=da.coords)
    result = da.weighted(w).mean("b")
    np.testing.assert_allclose(result, [2.0, 4.0])


def test_weights_with_extra_dim(da):
    w = DA([[1, 1, 1], [0, 0, 1]], dims=("k", "b"), coords={"b": [1, 2, 3]})
    result = da.weighted(w).mean("b")
    assert set(result.dims) == {"a", "k"}
    np.testing.assert_allclose(result.transpose("a", "k"), [[2, 3], [5, 6]])


def test_dim_only_in_weights(da):
    w = DA([1.0, 3.0], dims="k")
    result = da.weighted(w).mean("k")
    assert_allclose(result.transpose("a", "b"), da)


def test_dimension_order_does_not_matter(da):
    w = DA(np.arange(1.0, 7).reshape(2, 3), dims=("a", "b"), coords=da.coords)
    assert_allclose(da.weighted(w).mean("b"), da.weighted(w.T).mean("b"))


def test_unknown_dim_raises(da, weights):
    with pytest.raises(ValueError, match="not found"):
        da.weighted(weights).mean("nope")


# Alignment


def test_partial_overlap_uses_inner_join():
    d = DA([1.0, 2.0, 3.0], dims="x", coords={"x": [0, 1, 2]})
    w = DA([1.0, 3.0, 100.0], dims="x", coords={"x": [1, 2, 3]})
    assert_allclose(d.weighted(w).mean(), DA(2.75))


def test_alignment_is_by_label_not_position():
    d = DA([1.0, 2.0], dims="x", coords={"x": ["a", "b"]})
    w = DA([3.0, 1.0], dims="x", coords={"x": ["b", "a"]})
    assert_allclose(d.weighted(w).mean(), DA(1.75))


def test_exact_join_option_raises_on_mismatch():
    d = DA([1.0, 2.0], dims="x", coords={"x": [0, 1]})
    w = DA([1.0, 1.0], dims="x", coords={"x": [1, 2]})
    with xr.set_options(arithmetic_join="exact"):
        with pytest.raises(xr.AlignmentError):
            d.weighted(w).mean()


# Missing and non-finite values


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_is_skipped_along_with_its_weight(skipna):
    assert_allclose(wmean([1.0, nan, 3.0], [1, 100, 3], skipna=skipna), DA(2.5))


@pytest.mark.parametrize("w", [[1, 1], [1, 0]])
def test_skipna_false_propagates_nan(w):
    # also when the NaN has zero weight
    assert np.isnan(wmean([1.0, nan], w, skipna=False))


@pytest.mark.parametrize(
    "data, w",
    [
        ([nan, nan], [1, 1]),
        ([1.0, 2.0], [0, 0]),
        ([1.0, 2.0], [1, -1]),
        ([1.0, nan], [0, 1]),
        ([], []),
    ],
    ids=["all-nan", "zero-weights", "cancelling", "only-nan-weighted", "empty"],
)
def test_no_total_weight_gives_nan(data, w):
    assert np.isnan(wmean(np.array(data, float), np.array(w, float)))


def test_zero_weight_slice_does_not_affect_others():
    d = DA([[1.0, 2.0], [3.0, 4.0]], dims=("a", "x"))
    w = DA([[0, 0], [1, 1]], dims=("a", "x"))
    np.testing.assert_allclose(d.weighted(w).mean("x"), [nan, 3.5])


def test_infinite_value():
    assert wmean([1.0, np.inf], [1, 1]) == np.inf
    assert np.isnan(wmean([-np.inf, np.inf], [1, 1]))


@pytest.mark.parametrize("chunked", [False, True])
def test_nan_in_weights_raises(chunked):
    w = DA([1.0, nan], dims="x")
    if chunked:
        pytest.importorskip("dask")
        w = w.chunk(1)
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result = DA([1.0, 2.0], dims="x").weighted(w).mean()
        result.compute()


@pytest.mark.parametrize("w", [np.array([1, 2]), [1, 2], 1.0])
def test_non_dataarray_weights_raise(w):
    with pytest.raises(ValueError, match="must be a DataArray"):
        DA([1.0, 2.0], dims="x").weighted(w)


# Dtypes


@pytest.mark.parametrize("data_dtype", [np.int64, np.float32, np.float64])
@pytest.mark.parametrize("weight_dtype", [np.int64, np.float32, np.float64])
def test_numeric_dtypes(data_dtype, weight_dtype):
    result = wmean(np.array([1, 2], data_dtype), np.array([1, 3], weight_dtype))
    assert result.dtype.kind == "f"
    np.testing.assert_allclose(result, 1.75)


def test_bool_weights():
    assert_allclose(wmean([1, 2, 30], [True, True, False]), DA(1.5))


def test_bool_data():
    np.testing.assert_allclose(wmean([True, True, False], [1, 1, 1]), 2 / 3)


def test_complex_data_skips_nan():
    result = wmean([1 + 1j, 3 + 5j, nan], [1, 1, 1])
    np.testing.assert_allclose(result, 2 + 3j)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="bug: bool @ bool dot is a logical OR")
def test_bool_data_with_bool_weights():
    result = wmean([True, True, False], [True, True, True])
    np.testing.assert_allclose(result, 2 / 3)  # actually 1/3


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="bug: integer overflow in dot")
@pytest.mark.parametrize(
    "data, w, expected",
    [
        (np.int8([100, 100]), np.int8([1, 1]), 100),
        (np.float64([1, 1]), np.int8([100, 100]), 1),
        (np.int32([2**30] * 4), np.int32([1] * 4), 2**30),
    ],
    ids=["int8-numerator", "int8-sum-of-weights", "int32-numerator"],
)
def test_narrow_integers_do_not_overflow(data, w, expected):
    np.testing.assert_allclose(wmean(data, w), expected)


# Metadata and inputs


@pytest.mark.parametrize("keep_attrs", [None, True, False])
def test_attrs_and_name(keep_attrs):
    d = DA([1.0, 2.0], dims="x", name="n", attrs={"units": "K"})
    w = DA([1.0, 1.0], dims="x", attrs={"other": "weights"})
    result = d.weighted(w).mean(keep_attrs=keep_attrs)
    assert result.name == "n"
    assert result.attrs == ({} if keep_attrs is False else {"units": "K"})


def test_global_keep_attrs_false():
    d = DA([1.0, 2.0], dims="x", attrs={"units": "K"})
    with xr.set_options(keep_attrs=False):
        assert d.weighted(DA([1, 1], dims="x")).mean().attrs == {}


def test_inputs_are_not_modified(da, weights):
    da_before, w_before = da.copy(deep=True), weights.copy(deep=True)
    da.weighted(weights).mean("b")
    assert_equal(da, da_before)
    assert_equal(weights, w_before)


# Dask


@pytest.mark.parametrize("chunk_data, chunk_weights", [(True, False), (False, True), (True, True)])
@pytest.mark.parametrize("dim", ["a", "b", None])
def test_dask_matches_numpy_and_is_lazy(da, weights, chunk_data, chunk_weights, dim):
    pytest.importorskip("dask")
    expected = da.weighted(weights).mean(dim)
    d = da.chunk({"a": 1, "b": 2}) if chunk_data else da
    w = weights.chunk({"b": 2}) if chunk_weights else weights
    result = d.weighted(w).mean(dim)
    assert result.chunks is not None
    assert_allclose(result.compute(), expected)


# Properties, checked against an independent numpy reference

values = arrays(
    np.float64, (3, 4), elements=st.floats(-1e6, 1e6) | st.just(nan)
)
positive_weights = arrays(np.float64, 4, elements=st.floats(1e-3, 1e3))


@settings(deadline=None)
@given(values, positive_weights)
def test_matches_numpy_reference(data, w):
    result = DA(data, dims=("a", "b")).weighted(DA(w, dims="b")).mean("b")
    expected = [
        np.average(row[~np.isnan(row)], weights=w[~np.isnan(row)])
        if not np.isnan(row).all()
        else nan
        for row in data
    ]
    np.testing.assert_allclose(result, expected, rtol=1e-10, atol=1e-8)


@settings(deadline=None)
@given(
    arrays(np.float64, 5, elements=st.floats(-1e6, 1e6)),
    arrays(np.float64, 5, elements=st.floats(1e-3, 1e3)),
    st.floats(1e-3, 1e3),
)
def test_bounded_and_invariant_to_weight_scale(data, w, scale):
    result = wmean(data, w).item()
    assert data.min() - 1e-8 <= result <= data.max() + 1e-8
    np.testing.assert_allclose(wmean(data, w * scale), result, rtol=1e-10, atol=1e-8)
