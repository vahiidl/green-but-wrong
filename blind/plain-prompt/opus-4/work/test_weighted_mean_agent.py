"""Tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are hand-computed or come from ``reference_mean``, a plain
Python loop that shares no code with xarray's einsum-based implementation.
"""

import itertools
import math

import numpy as np
import pytest

import xarray as xr
from xarray import DataArray
from xarray.testing import assert_allclose, assert_equal, assert_identical

nan = np.nan


def reference_mean(data, weights, axes, skipna=True):
    """Weighted mean of ``data`` over ``axes``; ``weights`` has data's shape."""
    kept = [ax for ax in range(data.ndim) if ax not in axes]
    out = np.empty([data.shape[ax] for ax in kept])
    for out_idx in np.ndindex(out.shape):
        num = den = 0.0
        for idx in itertools.product(*(range(n) for n in data.shape)):
            if tuple(idx[ax] for ax in kept) != out_idx:
                continue
            if skipna and math.isnan(data[idx]):
                continue
            num += float(data[idx]) * float(weights[idx])
            den += float(weights[idx])
        out[out_idx] = num / den if den != 0 else nan
    return out


@pytest.fixture
def grid():
    """2 x 3 array with index, non-index and scalar coordinates, and one NaN."""
    return DataArray(
        [[nan, 1.0, 2.0], [3.0, 4.0, 5.0]],
        dims=("x", "y"),
        coords={
            "x": [10, 20],
            "y": ["a", "b", "c"],
            "x_aux": ("x", [5, 6]),
            "y_aux": ("y", [7, 8, 9]),
            "scalar": 4,
        },
        name="grid",
    )


# --- basic values ---------------------------------------------------------


@pytest.mark.parametrize(
    ("weights", "expected"),
    [
        ([1.0, 3.0], 1.75),
        ([3.0, 1.0], 1.25),
        ([1.0, 0.0], 1.0),
        ([0.25, 0.75], 1.75),
        ([-1.0, 3.0], 2.5),  # negative weights are used as given
        ([-1.0, -3.0], 1.75),  # a negative weight sum is still valid
        ([1e-300, 3e-300], 1.75),  # tiny, but not zero
    ],
)
def test_known_values(weights, expected):
    data = DataArray([1.0, 2.0], dims="x")
    result = data.weighted(DataArray(weights, dims="x")).mean()
    assert_allclose(result, DataArray(expected))


def test_equal_weights_match_unweighted_mean(grid):
    weights = DataArray([2.5, 2.5], dims="x", coords={"x": grid.x})
    assert_allclose(grid.weighted(weights).mean("x"), grid.mean("x"))


def test_inputs_are_not_modified(grid):
    weights = DataArray([1.0, 3.0], dims="x", coords={"x": grid.x})
    grid_before, weights_before = grid.copy(deep=True), weights.copy(deep=True)
    grid.weighted(weights).mean("x")
    assert_identical(grid, grid_before)
    assert_identical(weights, weights_before)


# --- weights summing to zero ----------------------------------------------


@pytest.mark.parametrize("weights", [[0.0, 0.0], [-1.0, 1.0], [0, 0]])
def test_zero_weight_sum_gives_nan(weights):
    data = DataArray([1.0, 2.0], dims="x")
    result = data.weighted(DataArray(weights, dims="x")).mean()
    assert_equal(result, DataArray(nan))


def test_zero_weight_sum_only_affects_its_own_slice():
    data = DataArray([[1.0, 2.0], [3.0, 5.0]], dims=("x", "y"))
    weights = DataArray([[0.0, 0.0], [1.0, 1.0]], dims=("x", "y"))
    result = data.weighted(weights).mean("y")
    assert_equal(result, DataArray([nan, 4.0], dims="x"))


def test_empty_dimension_gives_nan():
    empty = DataArray(np.zeros(0), dims="x")
    assert_equal(empty.weighted(empty).mean(), DataArray(nan))


# --- missing values in the data -------------------------------------------


@pytest.mark.parametrize(
    ("skipna", "expected"), [(None, 2.5), (True, 2.5), (False, nan)]
)
def test_skipna(skipna, expected):
    # Skipping must drop the NaN's weight too: (1*1 + 3*3) / (1 + 3) = 2.5.
    data = DataArray([1.0, nan, 3.0], dims="x")
    weights = DataArray([1.0, 100.0, 3.0], dims="x")
    result = data.weighted(weights).mean(skipna=skipna)
    assert_allclose(result, DataArray(expected))


def test_skipna_false_only_affects_slices_with_nan(grid):
    weights = DataArray([1.0, 3.0], dims="x", coords={"x": grid.x})
    result = grid.weighted(weights).mean("x", skipna=False)
    np.testing.assert_allclose(result.values, [nan, 3.25, 4.25])


@pytest.mark.parametrize("skipna", [None, True, False])
def test_all_nan_data_gives_nan(skipna):
    data = DataArray([nan, nan], dims="x")
    weights = DataArray([1.0, 2.0], dims="x")
    assert_equal(data.weighted(weights).mean(skipna=skipna), DataArray(nan))


def test_nan_gives_nan_when_remaining_weights_are_zero():
    data = DataArray([nan, 2.0], dims="x")
    weights = DataArray([1.0, 0.0], dims="x")
    assert_equal(data.weighted(weights).mean(), DataArray(nan))


# --- dim argument and broadcasting ----------------------------------------


@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize("weight_dims", [("x",), ("y",), ("z", "x"), ("x", "y", "z")])
@pytest.mark.parametrize(
    "dim", ["x", "y", ("x", "z"), ["z", "y"], ("x", "y", "z"), None, ...]
)
def test_matches_reference(dim, weight_dims, skipna):
    rng = np.random.default_rng(0)
    sizes = {"x": 2, "y": 3, "z": 4}
    data = DataArray(rng.normal(size=(2, 3, 4)), dims=("x", "y", "z"))
    data[0, 1, 2] = nan
    data[1, 0, 0] = nan
    weights = DataArray(
        rng.uniform(0.1, 2.0, size=[sizes[d] for d in weight_dims]), dims=weight_dims
    )

    if dim is None or dim is ...:
        reduced = data.dims
    else:
        reduced = (dim,) if isinstance(dim, str) else tuple(dim)
    expected = DataArray(
        reference_mean(
            data.values,
            weights.broadcast_like(data).transpose(*data.dims).values,
            [data.dims.index(d) for d in reduced],
            skipna=skipna,
        ),
        dims=[d for d in data.dims if d not in reduced],
    )

    result = data.weighted(weights).mean(dim, skipna=skipna)
    assert_allclose(result, expected)  # also checks dimension order


def test_dim_only_in_weights_is_added_to_result():
    data = DataArray([1.0, 2.0], dims="x")
    weights = DataArray([[1.0, 3.0], [1.0, 1.0]], dims=("z", "x"))
    result = data.weighted(weights).mean("x")
    assert_allclose(result, DataArray([1.75, 1.5], dims="z"))


def test_reduce_over_dim_only_in_weights():
    # Every data value is averaged with itself, so the data come back.
    data = DataArray([1.0, nan, 3.0], dims="x")
    weights = DataArray([1.0, 2.0], dims="z")
    assert_allclose(data.weighted(weights).mean("z"), data)


def test_empty_dim_list_reduces_nothing():
    data = DataArray([1.0, nan, 3.0], dims="x")
    weights = DataArray([2.0, 3.0, 0.0], dims="x")
    result = data.weighted(weights).mean([])
    assert_allclose(result, DataArray([1.0, nan, nan], dims="x"))


# --- alignment ------------------------------------------------------------


def test_weights_align_by_label_not_position():
    data = DataArray([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]}, dims="x")
    weights = DataArray([3.0, 0.0, 1.0], coords={"x": [2, 1, 0]}, dims="x")
    # (1*1 + 2*0 + 3*3) / 4; positional matching would give 1.5
    assert_allclose(data.weighted(weights).mean(), DataArray(2.5))


@pytest.mark.parametrize(
    ("weight_labels", "expected"),
    [([1, 2], 2.75), ([2, 99], 3.0), ([98, 99], nan)],
)
def test_only_overlapping_labels_are_used(weight_labels, expected):
    data = DataArray([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]}, dims="x")
    weights = DataArray([1.0, 3.0], coords={"x": weight_labels}, dims="x")
    assert_allclose(data.weighted(weights).mean(), DataArray(expected))


def test_exact_arithmetic_join_rejects_mismatched_labels():
    data = DataArray([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]}, dims="x")
    weights = DataArray([1.0, 3.0], coords={"x": [1, 2]}, dims="x")
    with xr.set_options(arithmetic_join="exact"):
        with pytest.raises(xr.AlignmentError):
            data.weighted(weights).mean()


def test_mismatched_sizes_without_labels_raise():
    data = DataArray([1.0, 2.0], dims="x")
    weights = DataArray([1.0, 2.0, 3.0], dims="x")
    with pytest.raises(xr.AlignmentError):
        data.weighted(weights).mean()


# --- coordinates, name and attributes -------------------------------------


@pytest.mark.parametrize(
    ("dim", "expected_coords"),
    [
        ("x", {"y", "y_aux", "scalar"}),
        ("y", {"x", "x_aux", "scalar"}),
        (None, {"scalar"}),
    ],
)
def test_coords_and_name(grid, dim, expected_coords):
    weights = DataArray([1.0, 3.0], dims="x", coords={"x": grid.x})
    result = grid.weighted(weights).mean(dim)
    assert set(result.coords) == expected_coords
    for name in expected_coords:
        assert_equal(result[name].variable, grid[name].variable)
    assert result.name == "grid"


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, {"units": "K"}),
        ({"keep_attrs": True}, {"units": "K"}),
        ({"keep_attrs": False}, {}),
    ],
)
def test_keep_attrs(kwargs, expected):
    data = DataArray([1.0, 2.0], dims="x", attrs={"units": "K"})
    weights = DataArray([1.0, 3.0], dims="x", attrs={"source": "weights"})
    assert data.weighted(weights).mean(**kwargs).attrs == expected


def test_keep_attrs_global_option():
    data = DataArray([1.0, 2.0], dims="x", attrs={"units": "K"})
    weights = DataArray([1.0, 3.0], dims="x")
    with xr.set_options(keep_attrs=False):
        assert data.weighted(weights).mean().attrs == {}


# --- dtypes ---------------------------------------------------------------


def test_integer_data_and_weights_use_true_division():
    data = DataArray([1, 2], dims="x")
    result = data.weighted(DataArray([1, 3], dims="x")).mean()
    assert_allclose(result, DataArray(1.75))
    assert result.dtype == np.float64


def test_float32_is_preserved():
    data = DataArray(np.array([1, 2], dtype="float32"), dims="x")
    weights = DataArray(np.array([1, 3], dtype="float32"), dims="x")
    result = data.weighted(weights).mean()
    assert_allclose(result, DataArray(np.float32(1.75)))
    assert result.dtype == np.float32


def test_boolean_weights_select_values():
    data = DataArray([1.0, 2.0, 6.0], dims="x")
    weights = DataArray([True, False, True], dims="x")
    assert_allclose(data.weighted(weights).mean(), DataArray(3.5))


def test_boolean_data_with_float_weights():
    data = DataArray([True, True, False], dims="x")
    weights = DataArray([1.0, 2.0, 1.0], dims="x")
    assert_allclose(data.weighted(weights).mean(), DataArray(0.75))


def test_complex_data_skips_nan():
    data = DataArray([1 + 1j, 2 + 0j, complex(nan, 1)], dims="x")
    weights = DataArray([1.0, 3.0, 100.0], dims="x")
    assert_allclose(data.weighted(weights).mean(), DataArray(1.75 + 0.25j))


def test_object_data_skips_nan():
    data = DataArray(np.array([1, 2, nan], dtype=object), dims="x")
    weights = DataArray([1.0, 3.0, 100.0], dims="x")
    assert float(data.weighted(weights).mean()) == pytest.approx(1.75)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="weighted sum of bool data and bool weights is a logical 'any', not a count",
)
def test_boolean_data_with_boolean_weights():
    data = DataArray([True, True, False], dims="x")
    weights = DataArray([True, True, True], dims="x")
    assert_allclose(data.weighted(weights).mean(), DataArray(2 / 3))


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="weighted sum is accumulated in the input integer dtype and overflows",
)
def test_small_integer_dtype_does_not_overflow():
    data = DataArray(np.array([100, 100], dtype="int8"), dims="x")
    weights = DataArray(np.array([2, 2], dtype="int8"), dims="x")
    # The unweighted data.mean() is correctly 100.
    assert float(data.weighted(weights).mean()) == pytest.approx(100)


# --- invalid input --------------------------------------------------------


@pytest.mark.parametrize("weights", [[1.0, 2.0], np.array([1.0, 2.0]), 1.0])
def test_weights_must_be_dataarray(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        DataArray([1.0, 2.0], dims="x").weighted(weights)


def test_nan_in_weights_raises():
    data = DataArray([1.0, 2.0], dims="x")
    with pytest.raises(ValueError, match="cannot contain missing values"):
        data.weighted(DataArray([1.0, nan], dims="x"))


@pytest.mark.parametrize("dim", ["missing", ("x", "missing")])
def test_unknown_dim_raises(dim):
    data = DataArray([1.0, 2.0], dims="x")
    weighted = data.weighted(DataArray([1.0, 3.0], dims="x"))
    with pytest.raises(ValueError, match="missing.*not found"):
        weighted.mean(dim)


# --- dask -----------------------------------------------------------------


@pytest.mark.parametrize("chunk_weights", [True, False])
@pytest.mark.parametrize("dim", ["x", "y", None])
def test_dask_is_lazy_and_matches_numpy(grid, dim, chunk_weights):
    pytest.importorskip("dask")
    weights = DataArray([1.0, 3.0], dims="x", coords={"x": grid.x})
    expected = grid.weighted(weights).mean(dim)

    lazy_weights = weights.chunk({"x": 1}) if chunk_weights else weights
    result = grid.chunk({"x": 1, "y": 2}).weighted(lazy_weights).mean(dim)
    assert result.chunks is not None
    assert_allclose(result.compute(), expected)


def test_dask_nan_in_weights_raises_on_compute(grid):
    pytest.importorskip("dask")
    weights = DataArray([1.0, nan], dims="x", coords={"x": grid.x}).chunk()
    result = grid.chunk().weighted(weights).mean("x")  # no error while lazy
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()
