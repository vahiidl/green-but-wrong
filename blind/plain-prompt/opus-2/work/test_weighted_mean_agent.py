"""Tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are worked out by hand, or come from ``np.average`` or the plain
Python loop in ``reference_mean``; none are produced by xarray's weighted code.
"""

import itertools

import numpy as np
import pytest

import xarray as xr
from xarray import DataArray
from xarray.testing import assert_allclose, assert_equal, assert_identical

nan = np.nan


def da1(values, dtype=None, **kwargs):
    """1D DataArray along ``x``."""
    return DataArray(np.array(values, dtype=dtype), dims="x", **kwargs)


@pytest.fixture
def grid():
    """2x3 array with dimension, non-dimension and scalar coordinates."""
    return DataArray(
        [[0.0, 1.0, 2.0], [3.0, 4.0, 5.0]],
        dims=("x", "y"),
        coords={
            "x": [10, 20],
            "y": [1, 2, 3],
            "xlabel": ("x", ["a", "b"]),
            "ylabel": ("y", ["p", "q", "r"]),
            "scalar": 5,
        },
        name="grid",
    )


# --- values ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("weights", "expected"),
    [
        pytest.param([1, 1, 1], 7 / 3, id="equal"),
        pytest.param([1, 2, 5], 25 / 8, id="unequal"),
        pytest.param([0.5, 0.25, 0.25], 2.0, id="normalised"),
        pytest.param([0, 1, 0], 2.0, id="selects-one"),
        pytest.param([3, 0, 1], 7 / 4, id="zero-ignored"),
        pytest.param([3, -1, 0], 0.5, id="negative"),
        pytest.param([True, False, True], 2.5, id="bool"),
        pytest.param([True, True, True], 7 / 3, id="bool-counted-not-ored"),
    ],
)
def test_values(weights, expected):
    result = da1([1.0, 2.0, 4.0]).weighted(da1(weights)).mean()
    assert_allclose(result, DataArray(expected))


@pytest.mark.parametrize("factor", [1e-6, -2.0, 1e6])
def test_invariant_to_weight_scale(factor):
    data, weights = da1([1.0, 2.0, 4.0]), da1([1.0, 2.0, 5.0])
    assert_allclose(data.weighted(weights * factor).mean(), DataArray(25 / 8))


def test_scalar_weights_give_plain_mean(grid):
    result = grid.weighted(DataArray(2.0)).mean("x")
    np.testing.assert_allclose(result, [1.5, 2.5, 3.5])


# --- zero sum of weights -----------------------------------------------------


@pytest.mark.parametrize("weights", [[0, 0], [0.0, 0.0], [False, False], [1, -1]])
@pytest.mark.parametrize("skipna", [None, True, False])
def test_weights_summing_to_zero_give_nan(weights, skipna):
    result = da1([1.0, 2.0]).weighted(da1(weights)).mean(skipna=skipna)
    assert_equal(result, DataArray(nan))


def test_zero_sum_only_affects_its_own_slice():
    data = DataArray([[1.0, 3.0], [5.0, 7.0]], dims=("x", "y"))
    weights = DataArray([[0, 0], [1, 1]], dims=("x", "y"))
    assert_equal(data.weighted(weights).mean("y"), da1([nan, 6.0]))


def test_empty_gives_nan():
    assert_equal(da1([], float).weighted(da1([], float)).mean(), DataArray(nan))


# --- missing data ------------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_skipped_along_with_its_weight(skipna):
    # (1*1 + 2*2 + 4*4) / (1 + 2 + 4); keeping the NaN's weight would give 2.1
    result = da1([1.0, 2.0, nan, 4.0]).weighted(da1([1, 2, 3, 4])).mean(skipna=skipna)
    assert_allclose(result, DataArray(3.0))


@pytest.mark.parametrize("nan_weight", [3, 0])
def test_skipna_false_propagates_nan(nan_weight):
    # A NaN propagates even with zero weight, since 0 * NaN is NaN
    result = da1([1.0, nan]).weighted(da1([1, nan_weight])).mean(skipna=False)
    assert_equal(result, DataArray(nan))


def test_skipna_false_without_nan():
    result = da1([1.0, 2.0]).weighted(da1([3, 1])).mean(skipna=False)
    assert_allclose(result, DataArray(1.25))


def test_all_nan():
    assert_equal(da1([nan, nan]).weighted(da1([1, 2])).mean(), DataArray(nan))


def test_only_valid_point_has_zero_weight():
    assert_equal(da1([1.0, nan]).weighted(da1([0, 2])).mean(), DataArray(nan))


@pytest.mark.parametrize(
    ("skipna", "expected"),
    [(None, [1.0, 3.5, nan]), (True, [1.0, 3.5, nan]), (False, [nan, 3.5, nan])],
)
def test_nan_mask_is_per_slice(skipna, expected):
    data = DataArray([[1.0, nan], [2.0, 4.0], [nan, nan]], dims=("x", "y"))
    weights = DataArray([1, 3], dims="y")
    assert_allclose(data.weighted(weights).mean("y", skipna=skipna), da1(expected))


# --- dimensions --------------------------------------------------------------


@pytest.mark.parametrize(
    ("dim", "dims", "expected"),
    [
        pytest.param("x", ("y",), [1.5, 2.5, 3.5], id="unweighted-dim"),
        pytest.param("y", ("x",), [1.25, 4.25], id="weighted-dim"),
        pytest.param(["y"], ("x",), [1.25, 4.25], id="list"),
        pytest.param(("x", "y"), (), 2.75, id="tuple"),
        pytest.param(None, (), 2.75, id="none"),
        pytest.param(..., (), 2.75, id="ellipsis"),
        pytest.param([], ("x", "y"), [[0, 1, 2], [3, 4, 5]], id="no-dims"),
    ],
)
def test_dim(grid, dim, dims, expected):
    result = grid.weighted(DataArray([1, 1, 2], dims="y")).mean(dim)
    assert result.dims == dims
    np.testing.assert_allclose(result, expected)


def test_dim_defaults_to_all(grid):
    weighted = grid.weighted(DataArray([1, 1, 2], dims="y"))
    assert_identical(weighted.mean(), weighted.mean(("x", "y")))


def test_weights_dimension_order_is_irrelevant(grid):
    weights = DataArray([[1, 2, 3], [4, 0, 1]], dims=("x", "y"))
    # y=0: (0*1 + 3*4)/5, y=1: (1*2 + 4*0)/2, y=2: (2*3 + 5*1)/4
    for w in (weights, weights.transpose("y", "x")):
        result = grid.weighted(w).mean("x")
        np.testing.assert_allclose(result, [2.4, 1.0, 2.75])


def test_weights_with_extra_dimension():
    data = da1([1.0, 3.0])
    weights = DataArray([[1, 1], [3, 1], [0, 0]], dims=("z", "x"))

    expected = DataArray([2.0, 1.5, nan], dims="z")
    assert_allclose(data.weighted(weights).mean("x"), expected)
    # Reduced over z only, each value is averaged with itself
    assert_allclose(data.weighted(weights).mean("z"), data)
    # (1*(1+3) + 3*(1+1)) / 6
    assert_allclose(data.weighted(weights).mean(), DataArray(10 / 6))


def test_nan_with_extra_weight_dimension():
    weights = DataArray([[1, 1, 2], [3, 5, 1]], dims=("z", "x"))
    result = da1([1.0, nan, 4.0]).weighted(weights).mean("x")
    assert_allclose(result, DataArray([3.0, 7 / 4], dims="z"))


def test_unknown_dim_raises(grid):
    weighted = grid.weighted(DataArray([1, 1, 2], dims="y"))
    with pytest.raises(ValueError, match="not found in DataArrayWeighted dimensions"):
        weighted.mean("missing")
    with pytest.raises(ValueError, match="missing"):
        weighted.mean(["x", "missing"])


# --- alignment ---------------------------------------------------------------


def test_weights_aligned_by_label_not_position():
    data = da1([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]})
    weights = da1([5, 2, 1], coords={"x": [2, 1, 0]})
    assert_allclose(data.weighted(weights).mean(), DataArray(20 / 8))


@pytest.mark.parametrize("join", ["inner", "outer", "left", "right"])
def test_partial_overlap_uses_common_labels(join):
    data = da1([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]})
    weights = da1([1, 2, 5], coords={"x": [1, 2, 3]})
    with xr.set_options(arithmetic_join=join):
        result = data.weighted(weights).mean()
    assert_allclose(result, DataArray(8 / 3))


def test_no_overlap_gives_nan():
    data = da1([1.0, 2.0], coords={"x": [0, 1]})
    weights = da1([1, 1], coords={"x": [5, 6]})
    assert_equal(data.weighted(weights).mean(), DataArray(nan))


def test_exact_join_rejects_mismatched_labels():
    data = da1([1.0, 2.0], coords={"x": [0, 1]})
    weights = da1([1, 1], coords={"x": [1, 2]})
    with (
        xr.set_options(arithmetic_join="exact"),
        pytest.raises(xr.AlignmentError, match="exact"),
    ):
        data.weighted(weights).mean()


def test_size_mismatch_without_labels_raises():
    with pytest.raises(xr.AlignmentError, match="conflicting dimension sizes"):
        da1([1.0, 2.0, 3.0]).weighted(da1([1, 1])).mean()


# --- weights validation ------------------------------------------------------


@pytest.mark.parametrize("weights", [[1, 2], np.array([1, 2]), 1.0])
def test_weights_must_be_dataarray(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        da1([1.0, 2.0]).weighted(weights)


def test_nan_weights_raise_and_fillna_fixes_them():
    data, weights = da1([1.0, 2.0]), da1([1.0, nan])
    with pytest.raises(ValueError, match="cannot contain missing values"):
        data.weighted(weights)
    assert_allclose(data.weighted(weights.fillna(0)).mean(), DataArray(1.0))


# --- dtypes ------------------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True, False])
@pytest.mark.parametrize("dtype", ["int64", "bool"])
def test_non_float_data(dtype, skipna):
    result = da1([1, 0, 1], dtype).weighted(da1([1, 2, 1])).mean(skipna=skipna)
    assert result.dtype == "float64"
    assert_allclose(result, DataArray(0.5))


@pytest.mark.xfail(
    raises=AssertionError,
    strict=True,
    reason="dot of two bool arrays returns bool, so the weighted sum saturates at 1",
)
def test_bool_data_with_bool_weights():
    result = da1([True, False, True]).weighted(da1([True, True, True])).mean()
    assert_allclose(result, DataArray(2 / 3))


def test_float32_preserved():
    result = da1([1, 2, nan], "float32").weighted(da1([1, 3, 1], "float32")).mean()
    assert result.dtype == "float32"
    assert_allclose(result, DataArray(np.float32(1.75)))


def test_complex():
    result = da1([1 + 1j, nan, 3]).weighted(da1([1, 5, 3])).mean()
    assert_allclose(result, DataArray(2.5 + 0.25j))


def test_object_data_skips_none():
    result = da1([1, None, 3], object).weighted(da1([1, 1, 3])).mean()
    assert float(result) == pytest.approx(2.5)


@pytest.mark.xfail(
    raises=AssertionError,
    strict=True,
    reason="weights are summed in their own dtype, so the sum overflows; "
    "(da * w).sum() / w.sum() is correct",
)
@pytest.mark.parametrize("dtype", ["int8", "uint8", "int16", "int32"])
def test_large_integer_weights_do_not_overflow(dtype):
    big = np.iinfo(dtype).max
    result = da1([1.0, 2.0]).weighted(da1([big, big], dtype)).mean()
    assert_allclose(result, DataArray(1.5))


@pytest.mark.xfail(
    raises=AssertionError,
    strict=True,
    reason="products are summed in the input dtype, so the weighted sum overflows",
)
def test_small_integer_data_does_not_overflow():
    result = da1([100, 100], "int8").weighted(da1([1, 1], "int8")).mean()
    assert_allclose(result, DataArray(100.0))


# --- metadata and inputs -----------------------------------------------------


def test_name_and_coords(grid):
    weights = DataArray([1, 1, 2], dims="y", name="w")
    expected = DataArray(
        [1.25, 4.25],
        dims="x",
        coords={"x": [10, 20], "xlabel": ("x", ["a", "b"]), "scalar": 5},
        name="grid",
    )
    assert_identical(grid.weighted(weights).mean("y"), expected)


@pytest.mark.parametrize(
    ("option", "keep_attrs", "kept"),
    [
        ("default", None, True),
        ("default", True, True),
        ("default", False, False),
        (False, None, False),
        (False, True, True),
        (True, False, False),
    ],
)
def test_keep_attrs(option, keep_attrs, kept):
    data = da1([1.0, 2.0], attrs={"units": "m"})
    weights = da1([1, 1], attrs={"units": "kg", "source": "weights"})
    with xr.set_options(keep_attrs=option):
        result = data.weighted(weights).mean(keep_attrs=keep_attrs)
    assert result.attrs == ({"units": "m"} if kept else {})


def test_keep_attrs_applies_to_coords(grid):
    grid["x"].attrs["units"] = "km"
    weighted = grid.weighted(DataArray([1, 1, 2], dims="y"))
    assert weighted.mean("y", keep_attrs=True)["x"].attrs == {"units": "km"}
    assert weighted.mean("y", keep_attrs=False)["x"].attrs == {}
    assert grid["x"].attrs == {"units": "km"}


def test_inputs_not_modified():
    data = da1([1.0, nan, 3.0], attrs={"a": 1}, coords={"x": [0, 1, 2]})
    weights = da1([1, 0, 3], attrs={"b": 2}, coords={"x": [0, 1, 2]})
    data_before, weights_before = data.copy(deep=True), weights.copy(deep=True)
    data.weighted(weights).mean(keep_attrs=False)
    assert_identical(data, data_before)
    assert_identical(weights, weights_before)


# --- comparison with independent implementations -----------------------------


@pytest.mark.parametrize("axis", [0, 1, 2])
def test_matches_numpy_average(axis):
    rng = np.random.default_rng(0)
    values, weights = rng.normal(size=(2, 3, 4, 5))
    dims = ("a", "b", "c")
    result = DataArray(values, dims=dims).weighted(DataArray(weights, dims=dims))
    np.testing.assert_allclose(
        result.mean(dims[axis]), np.average(values, axis=axis, weights=weights)
    )


def reference_mean(values, weights, axes, skipna):
    """Weighted mean of equally shaped arrays, one element at a time."""
    kept = [i for i in range(values.ndim) if i not in axes]
    out = np.empty([values.shape[i] for i in kept])
    for out_index in np.ndindex(*out.shape):
        total = weight_sum = 0.0
        for index in np.ndindex(*values.shape):
            if tuple(index[i] for i in kept) != out_index:
                continue
            if skipna and np.isnan(values[index]):
                continue
            total += values[index] * weights[index]
            weight_sum += weights[index]
        out[out_index] = total / weight_sum if weight_sum else nan
    return out


@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize(
    "dim", [d for n in (1, 2, 3) for d in itertools.combinations("abc", n)]
)
@pytest.mark.parametrize("weight_dims", ["b", "ca", "abc"])
def test_matches_reference_with_nans(weight_dims, dim, skipna):
    rng = np.random.default_rng(1)
    sizes = {"a": 3, "b": 4, "c": 2}
    values = rng.normal(size=(3, 4, 2))
    values[rng.random(values.shape) < 0.2] = nan
    assert np.isnan(values).any()
    data = DataArray(values, dims=("a", "b", "c"))
    # Small non-negative integers, so that some of the weights are zero
    weights = DataArray(
        rng.integers(0, 4, size=[sizes[d] for d in weight_dims]), dims=list(weight_dims)
    )

    result = data.weighted(weights).mean(dim, skipna=skipna)

    full_weights = weights.broadcast_like(data).transpose("a", "b", "c").values
    axes = ["abc".index(d) for d in dim]
    assert result.dims == tuple(d for d in "abc" if d not in dim)
    np.testing.assert_allclose(
        result, reference_mean(values, full_weights, axes, skipna), atol=1e-12
    )


# --- dask --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("chunk_data", "chunk_weights"), [(True, True), (True, False), (False, True)]
)
@pytest.mark.parametrize("dim", ["x", "y", None])
def test_dask_is_lazy_and_correct(chunk_data, chunk_weights, dim):
    dask = pytest.importorskip("dask")
    data = DataArray([[1.0, nan, 3.0], [4.0, 5.0, 6.0]], dims=("x", "y"))
    weights = DataArray([[1, 2, 0], [3, 1, 1]], dims=("x", "y"))
    expected = {
        "x": DataArray([13 / 4, 5.0, 6.0], dims="y"),
        "y": da1([1.0, 23 / 5]),
        None: DataArray(24 / 6),
    }[dim]
    if chunk_data:
        data = data.chunk({"x": 1, "y": 2})
    if chunk_weights:
        weights = weights.chunk({"x": 1, "y": 2})

    def fail(*args, **kwargs):
        raise AssertionError("computed eagerly")

    with dask.config.set(scheduler=fail):
        result = data.weighted(weights).mean(dim)

    assert result.chunks is not None
    assert_allclose(result.compute(scheduler="sync"), expected)


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask")
    weights = da1([1.0, nan]).chunk({"x": 1})
    result = da1([1.0, 2.0]).weighted(weights).mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute(scheduler="sync")
