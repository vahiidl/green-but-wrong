"""Tests for ``DataArray.weighted(weights).mean(...)``.

Tests marked ``xfail(strict=True)`` assert the mathematically correct result for
cases where xarray currently returns a wrong one. They start failing (XPASS) once
the behaviour is fixed, so the marker can then be removed.
"""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

import xarray as xr
from xarray import DataArray
from xarray.testing import assert_allclose, assert_equal, assert_identical

nan = np.nan


def da(values, dims="x", **kwargs):
    return DataArray(values, dims=dims, **kwargs)


def wmean(data, weights, **kwargs):
    return da(data).weighted(da(weights)).mean(**kwargs)


@pytest.fixture
def data_2d():
    return da(
        [[1.0, 2.0, 3.0], [4.0, nan, 6.0]],
        dims=("a", "b"),
        coords={"a": [10, 20], "b": [1, 2, 3]},
        name="t",
    )


@pytest.fixture
def weights_2d():
    return da(
        [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]],
        dims=("a", "b"),
        coords={"a": [10, 20], "b": [1, 2, 3]},
    )


# --- basic values -----------------------------------------------------------


@pytest.mark.parametrize(
    "data, weights, expected",
    [
        ([1, 2, 3], [1, 1, 1], 2.0),
        ([1.0, 2.0], [4.0, 6.0], 1.6),
        ([1.0, 2.0, 100.0], [1.0, 1.0, 0.0], 1.5),
        ([5.0], [0.3], 5.0),
        ([-1.0, -3.0], [1.0, 3.0], -2.5),
        ([1.0, 3.0], [-1.0, -3.0], 2.5),  # all-negative weights
        ([1.0, 2.0], [2.0, -1.0], 0.0),  # mixed signs, non-zero total
    ],
)
def test_known_values(data, weights, expected):
    assert_allclose(wmean(data, weights), DataArray(expected))


@pytest.mark.parametrize("scale", [1e-6, 1.0, 7.0, 1e6, -2.0])
def test_invariant_to_weight_scale(data_2d, weights_2d, scale):
    expected = data_2d.weighted(weights_2d).mean("b")
    actual = data_2d.weighted(weights_2d * scale).mean("b")
    assert_allclose(actual, expected)


# --- dimensions -------------------------------------------------------------


@pytest.mark.parametrize(
    "dim, expected",
    [
        ("a", da([17 / 5, 2.0, 45 / 9], dims="b", coords={"b": [1, 2, 3]})),
        ("b", da([14 / 6, 52 / 10], dims="a", coords={"a": [10, 20]})),
        (None, DataArray(66 / 16)),
        (..., DataArray(66 / 16)),
        (["a", "b"], DataArray(66 / 16)),
        (("b", "a"), DataArray(66 / 16)),
    ],
)
def test_dim(data_2d, weights_2d, dim, expected):
    actual = data_2d.weighted(weights_2d).mean(dim)
    assert_allclose(actual, expected.rename("t"))


def test_empty_dim_list_reduces_nothing(data_2d, weights_2d):
    actual = data_2d.weighted(weights_2d).mean([])
    assert_allclose(actual, data_2d)


@pytest.mark.parametrize("dim", ["z", ["a", "z"]])
def test_unknown_dim_raises(data_2d, weights_2d, dim):
    with pytest.raises(ValueError, match="not found"):
        data_2d.weighted(weights_2d).mean(dim)


def test_weights_with_subset_of_data_dims(data_2d):
    weights = da([1.0, 2.0, 3.0], dims="b", coords={"b": [1, 2, 3]})
    expected = da([14 / 6, 22 / 4], dims="a", coords={"a": [10, 20]}, name="t")
    assert_allclose(data_2d.weighted(weights).mean("b"), expected)


def test_weights_with_extra_dim():
    data = da([1.0, 3.0])
    weights = da([[1.0, 1.0], [1.0, 3.0]], dims=("y", "x"))
    assert_allclose(data.weighted(weights).mean("x"), da([2.0, 2.5], dims="y"))
    # reducing only the weights-only dim leaves the data values
    assert_allclose(data.weighted(weights).mean("y"), data)


def test_dimension_order_of_weights_is_irrelevant(data_2d, weights_2d):
    expected = data_2d.weighted(weights_2d).mean("a")
    actual = data_2d.weighted(weights_2d.transpose("b", "a")).mean("a")
    assert_allclose(actual, expected)


def test_scalar_data_and_weights():
    actual = DataArray(3.0).weighted(DataArray(2.0)).mean()
    assert_allclose(actual, DataArray(3.0))


# --- missing values ---------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_data_is_excluded_along_with_its_weight(skipna):
    assert_allclose(wmean([1.0, nan, 4.0], [1, 100, 2], skipna=skipna), DataArray(3.0))


@pytest.mark.parametrize("weight_on_nan", [0.0, 1.0])
def test_skipna_false_propagates_nan(weight_on_nan):
    assert np.isnan(wmean([1.0, nan], [1.0, weight_on_nan], skipna=False))


def test_skipna_false_only_affects_slices_with_nan(data_2d, weights_2d):
    actual = data_2d.weighted(weights_2d).mean("b", skipna=False)
    np.testing.assert_allclose(actual, [14 / 6, nan])


@pytest.mark.parametrize("skipna", [None, True, False])
def test_all_nan_data(skipna):
    assert np.isnan(wmean([nan, nan], [1, 1], skipna=skipna))


@pytest.mark.parametrize(
    "data, weights",
    [
        ([1.0, 2.0], [0.0, 0.0]),
        ([1.0, 2.0], [1.0, -1.0]),
        ([1.0, nan], [0.0, 1.0]),  # valid data carry zero total weight
        ([], []),
    ],
)
def test_zero_sum_of_weights_gives_nan(data, weights):
    assert np.isnan(wmean(data, weights))


@pytest.mark.parametrize("weights", [[1.0, nan], [nan, nan]])
def test_nan_weights_raise(weights):
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da([1.0, 2.0]).weighted(da(weights))


def test_object_data_skips_nan_by_default():
    data = np.array([1.0, nan], dtype=object)
    assert float(wmean(data, [1, 1])) == 1.0


def test_infinite_data():
    assert np.isposinf(wmean([1.0, np.inf], [1.0, 1.0]))
    # IEEE semantics, as in np.average: inf * 0 is nan
    with np.errstate(invalid="ignore"):
        assert np.isnan(wmean([1.0, np.inf], [1.0, 0.0]))


# --- dtypes -----------------------------------------------------------------


@pytest.mark.parametrize(
    "data, weights, expected",
    [
        ([1, 2], [1, 3], 1.75),  # integer input gives a non-truncated result
        ([True, False], [1, 3], 0.25),
        ([1, 3], [True, True], 2.0),  # bool weights are counted, not OR-ed
        ([1, 3], [True, False], 1.0),
    ],
)
def test_int_and_bool_inputs(data, weights, expected):
    actual = wmean(data, weights)
    assert actual.dtype.kind == "f"
    assert_allclose(actual, DataArray(expected))


def test_float32_is_preserved():
    data = np.array([1, 2], dtype=np.float32)
    actual = wmean(data, data)
    assert actual.dtype == np.float32
    np.testing.assert_allclose(actual, 5 / 3, rtol=1e-6)


def test_complex_data():
    actual = wmean([1 + 1j, 3 + 5j, complex(nan, 0)], [1, 3, 1])
    np.testing.assert_allclose(actual, 2.5 + 4j)


@pytest.mark.xfail(strict=True, reason="dot of two bool arrays is a logical OR")
def test_bool_data_with_bool_weights():
    # currently returns 0.5
    assert float(wmean([True, True], [True, True])) == 1.0


@pytest.mark.xfail(strict=True, reason="integer products/sums silently overflow")
@pytest.mark.parametrize(
    "dtype, value",
    [
        ("int8", 100),
        ("uint8", 200),
        ("int16", 30_000),
        ("int32", 2_000_000_000),
        ("int64", 2**62),
    ],
)
def test_integer_data_and_weights_do_not_overflow(dtype, value):
    data = np.array([value, value], dtype=dtype)
    weights = np.array([2, 2], dtype=dtype)
    np.testing.assert_allclose(wmean(data, weights), value)


# --- coordinates, alignment, metadata ---------------------------------------


@pytest.mark.parametrize("join", ["inner", "left", "outer"])
def test_partially_overlapping_coords(join):
    data = da([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]})
    weights = da([1.0, 3.0, 100.0], coords={"x": [1, 2, 3]})
    with xr.set_options(arithmetic_join=join):
        actual = data.weighted(weights).mean()
    assert_allclose(actual, DataArray(2.75))


def test_exact_join_raises_on_mismatched_coords():
    data = da([1.0, 2.0], coords={"x": [0, 1]})
    weights = da([1.0, 1.0], coords={"x": [1, 2]})
    with xr.set_options(arithmetic_join="exact"):
        with pytest.raises(xr.AlignmentError):
            data.weighted(weights).mean()


def test_no_coordinate_overlap_gives_nan():
    data = da([1.0, 2.0], coords={"x": [0, 1]})
    weights = da([1.0, 1.0], coords={"x": [2, 3]})
    assert np.isnan(data.weighted(weights).mean())


def test_aligns_by_label_not_position():
    data = da([1.0, 2.0], coords={"x": ["a", "b"]})
    weights = da([3.0, 1.0], coords={"x": ["b", "a"]})
    assert_allclose(data.weighted(weights).mean(), DataArray(1.75))


def test_coords_on_unreduced_dims_are_kept(data_2d, weights_2d):
    data = data_2d.assign_coords(la=("a", ["p", "q"]), lb=("b", list("rst")))
    actual = data.weighted(weights_2d).mean("b")
    assert set(actual.coords) == {"a", "la"}
    assert_equal(actual["la"], data["la"])


@pytest.mark.parametrize("name", ["t", None])
def test_name_is_preserved(name):
    data = da([1.0, 2.0], name=name)
    assert data.weighted(da([1, 1], name="w")).mean().name == name


@pytest.mark.parametrize(
    "option, keep_attrs, kept",
    [
        ("default", None, True),
        ("default", True, True),
        ("default", False, False),
        (True, None, True),
        (True, False, False),
        (False, None, False),
        (False, True, True),
    ],
)
def test_keep_attrs(option, keep_attrs, kept):
    data = da([1.0, 2.0], attrs={"units": "K"})
    weights = da([1.0, 1.0], attrs={"units": "weight"})
    with xr.set_options(keep_attrs=option):
        actual = data.weighted(weights).mean(keep_attrs=keep_attrs)
    assert actual.attrs == ({"units": "K"} if kept else {})


def test_inputs_are_not_modified(data_2d, weights_2d):
    data_before, weights_before = data_2d.copy(), weights_2d.copy()
    data_2d.weighted(weights_2d).mean("a")
    assert_identical(data_2d, data_before)
    assert_identical(weights_2d, weights_before)


@pytest.mark.parametrize("weights", [[1.0, 2.0], np.array([1.0, 2.0])])
def test_weights_must_be_a_dataarray(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        da([1.0, 2.0]).weighted(weights)


# --- dask -------------------------------------------------------------------


@pytest.mark.parametrize("chunk_data", [True, False])
@pytest.mark.parametrize("chunk_weights", [True, False])
@pytest.mark.parametrize("skipna", [True, False])
def test_dask_matches_numpy(data_2d, weights_2d, chunk_data, chunk_weights, skipna):
    pytest.importorskip("dask")
    expected = data_2d.weighted(weights_2d).mean("b", skipna=skipna)
    data = data_2d.chunk(b=2) if chunk_data else data_2d
    weights = weights_2d.chunk(b=1) if chunk_weights else weights_2d

    actual = data.weighted(weights).mean("b", skipna=skipna)

    assert (actual.chunks is not None) == (chunk_data or chunk_weights)
    assert_allclose(actual.compute(), expected)


def test_dask_is_lazy_and_checks_nan_weights_on_compute():
    pytest.importorskip("dask")
    from dask.callbacks import Callback

    def fail(*args):
        raise AssertionError("computed eagerly")

    data = da([1.0, 2.0]).chunk(x=1)
    weights = da([1.0, nan]).chunk(x=1)
    with Callback(start=fail):
        result = data.weighted(weights).mean()

    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()


# --- property-based ---------------------------------------------------------

shape = st.shared(st.tuples(st.integers(1, 5), st.integers(1, 5)), key="shape")
values = st.floats(-1e6, 1e6)
# bounded away from zero so the reference computation is well conditioned
positive = st.floats(1e-3, 1e3)


@given(
    data=arrays(float, shape, elements=values | st.just(nan)),
    weights=arrays(float, shape, elements=positive | st.just(0.0)),
)
def test_matches_numpy_reference(data, weights):
    actual = da(data, dims=("a", "b")).weighted(da(weights, dims=("a", "b"))).mean("b")

    valid = ~np.isnan(data)
    total = np.where(valid, weights, 0).sum(axis=1)
    numerator = np.where(valid, data * weights, 0).sum(axis=1)
    with np.errstate(invalid="ignore"):
        expected = numerator / total

    np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-8)


@given(
    data=arrays(float, shape, elements=values),
    weights=arrays(float, shape, elements=positive),
)
def test_positive_weights_keep_mean_within_data_range(data, weights):
    actual = float(
        da(data, dims=("a", "b")).weighted(da(weights, dims=("a", "b"))).mean()
    )
    tol = 1e-8
    assert data.min() - tol <= actual <= data.max() + tol
