"""Tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are hand-computed or come from ``reference_mean``, a plain Python
loop which shares no code with xarray. Known defects are strict xfails: they
assert the *correct* value and will start failing the suite once xarray is fixed.
"""

import math

import numpy as np
import pytest

import xarray as xr
from xarray.testing import assert_allclose, assert_equal, assert_identical


def da1(values, dtype=None, dim="x", **kwargs):
    return xr.DataArray(np.asarray(values, dtype=dtype), dims=dim, **kwargs)


def reference_mean(data, weights):
    """NaN-skipping weighted mean over all elements of two equal-shape arrays."""
    num = den = 0.0
    for d, w in zip(np.ravel(data).tolist(), np.ravel(weights).tolist(), strict=True):
        if not math.isnan(d):
            num += d * w
            den += w
    return num / den if den != 0 else math.nan


@pytest.fixture
def grid():
    return xr.DataArray(
        [[0.0, 1.0, 2.0], [3.0, 4.0, 5.0]],
        dims=("x", "y"),
        coords={
            "x": ("x", [10, 20], {"axis": "X"}),
            "y": [1, 2, 3],
            "label": ("x", ["a", "b"]),
            "y_aux": ("y", [7, 8, 9]),
            "scalar": 5,
        },
        name="temp",
        attrs={"units": "K"},
    )


@pytest.fixture
def y_weights():
    return xr.DataArray(
        [1.0, 2.0, 3.0],
        dims="y",
        coords={"y": [1, 2, 3]},
        name="w",
        attrs={"source": "weights"},
    )


# --- values -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "weights", "expected"),
    [
        ([1.0, 2.0], [1.0, 3.0], 1.75),
        ([1.0, 2.0], [0.0, 2.0], 2.0),  # zero weight excludes a value
        ([1.0, 2.0], [-1.0, 3.0], 2.5),  # negative weights are allowed
        ([1, 2], [1, 3], 1.75),  # integers use true division
        ([1.0, 2.0, 4.0], [True, False, True], 2.5),
        ([1, 2, 4], [True, True, True], 7 / 3),  # bool weights are counted
        ([True, True, False, False], [1, 1, 1, 1], 0.5),
        ([1 + 1j, 3 + 3j], [1.0, 3.0], 2.5 + 2.5j),
        ([7.0], [0.5], 7.0),
    ],
)
def test_values(data, weights, expected):
    result = da1(data).weighted(da1(weights)).mean()
    assert_allclose(result, xr.DataArray(expected))


def test_constant_weights_equal_unweighted_mean(grid):
    result = grid.weighted(xr.full_like(grid, 2.5)).mean("y")
    assert_allclose(result, grid.mean("y"))


def test_scalar_weights():
    assert_allclose(
        da1([1.0, 2.0]).weighted(xr.DataArray(2.0)).mean(), xr.DataArray(1.5)
    )


def test_invariant_to_weight_scale(grid, y_weights):
    assert_allclose(
        grid.weighted(y_weights * 1e6).mean("y"), grid.weighted(y_weights).mean("y")
    )


def test_float32_dtype_is_preserved():
    result = da1([1, 2], "f4").weighted(da1([1, 3], "f4")).mean()
    assert result.dtype == np.float32
    assert result.item() == 1.75


def test_inputs_not_modified(grid, y_weights):
    grid[0, 0] = np.nan
    before, w_before = grid.copy(deep=True), y_weights.copy(deep=True)
    grid.weighted(y_weights).mean("y", keep_attrs=False)
    assert_identical(grid, before)
    assert_identical(y_weights, w_before)


# --- zero total weight ------------------------------------------------------


@pytest.mark.parametrize("weights", [[0.0, 0.0], [-1.0, 1.0], [0, 0], [False, False]])
def test_weights_summing_to_zero_give_nan(weights):
    # data chosen so the weighted sum is non-zero for [-1, 1]: must be NaN, not inf
    assert np.isnan(da1([1.0, 2.0]).weighted(da1(weights)).mean().item())


def test_zero_total_weight_only_affects_its_own_slice():
    data = xr.DataArray([[1.0, 2.0], [3.0, 5.0]], dims=("x", "y"))
    weights = xr.DataArray([[0.0, 0.0], [1.0, 1.0]], dims=("x", "y"))
    assert_allclose(data.weighted(weights).mean("y"), da1([np.nan, 4.0]))


def test_empty_array_gives_nan():
    assert np.isnan(da1([], float).weighted(da1([], float)).mean().item())


# --- missing data -----------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
@pytest.mark.parametrize(
    ("data", "expected"),
    [
        # weight of the missing value must leave the denominator too
        ([1.0, np.nan, 4.0], 3.25),
        ([np.nan, np.nan, 4.0], 4.0),
        ([np.nan, np.nan, np.nan], np.nan),
    ],
)
def test_nan_skipped(data, expected, skipna):
    result = da1(data).weighted(da1([1.0, 2.0, 3.0])).mean(skipna=skipna)
    assert_allclose(result, xr.DataArray(expected))


def test_skipna_false_propagates_nan_per_slice():
    data = xr.DataArray([[1.0, np.nan], [2.0, 4.0]], dims=("x", "y"))
    result = data.weighted(da1([1.0, 3.0], dim="y")).mean("y", skipna=False)
    assert_allclose(result, da1([np.nan, 3.5]))


@pytest.mark.parametrize("skipna", [None, True, False])
def test_skipna_irrelevant_for_integers(skipna):
    result = da1([1, 2]).weighted(da1([1, 3])).mean(skipna=skipna)
    assert_allclose(result, xr.DataArray(1.75))


def test_object_dtype_skips_nan_by_default():
    result = da1([1.0, np.nan, 4.0], object).weighted(da1([1.0, 2.0, 3.0])).mean()
    assert float(result) == pytest.approx(3.25)


# --- dimensions -------------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, False])
@pytest.mark.parametrize("dim", ["a", "b", "c", ("a", "c"), ["b", "c"], None, ...])
def test_matches_reference_3d(dim, skipna):
    rng = np.random.default_rng(0)
    dims = ("a", "b", "c")
    values = rng.normal(size=(2, 3, 4))
    if skipna is None:
        values[rng.random(values.shape) < 0.25] = np.nan
    data = xr.DataArray(values, dims=dims)
    weights = xr.DataArray(rng.random(values.shape), dims=dims)

    if dim is None or dim is ...:
        reduced = dims
    else:
        reduced = (dim,) if isinstance(dim, str) else dim
    kept = [d for d in dims if d not in reduced]
    expected = np.empty([data.sizes[d] for d in kept])
    for idx in np.ndindex(expected.shape):
        sel = dict(zip(kept, idx, strict=True))
        expected[idx] = reference_mean(data.isel(sel).values, weights.isel(sel).values)

    result = data.weighted(weights).mean(dim, skipna=skipna)
    assert_allclose(result, xr.DataArray(expected, dims=kept))


def test_weights_missing_a_data_dim(grid, y_weights):
    weighted = grid.weighted(y_weights)
    np.testing.assert_allclose(weighted.mean("y"), [8 / 6, 26 / 6])
    # reducing the dim without weights is an ordinary mean
    np.testing.assert_allclose(weighted.mean("x"), [1.5, 2.5, 3.5])
    np.testing.assert_allclose(weighted.mean(), 17 / 6)


def test_weights_with_extra_dim():
    data = da1([1.0, 2.0])
    weights = xr.DataArray([[1.0, 0.0, 1.0], [0.0, 1.0, 3.0]], dims=("x", "k"))
    weighted = data.weighted(weights)
    assert_allclose(weighted.mean("x"), da1([1.0, 2.0, 1.75], dim="k"))
    assert_allclose(weighted.mean("k"), data)
    assert_allclose(weighted.mean(), xr.DataArray(10 / 6))


def test_weights_with_extra_dim_and_missing_data():
    data = da1([1.0, np.nan, 3.0])
    weights = xr.DataArray([[1.0, 0.0], [5.0, 5.0], [1.0, 0.0]], dims=("x", "k"))
    assert_allclose(data.weighted(weights).mean("x"), da1([2.0, np.nan], dim="k"))


def test_weights_matched_by_dim_name_not_position(grid):
    weights = xr.DataArray(np.arange(1.0, 7.0).reshape(2, 3), dims=("x", "y"))
    assert_allclose(
        grid.weighted(weights.transpose("y", "x")).mean("y"),
        grid.weighted(weights).mean("y"),
    )


def test_empty_dim_list_reduces_nothing(grid, y_weights):
    assert_allclose(grid.weighted(y_weights).mean([]), grid)


@pytest.mark.parametrize("dim", ["nope", ["x", "nope"]])
def test_unknown_dim_raises(grid, y_weights, dim):
    with pytest.raises(ValueError, match=r"nope.*not found in DataArrayWeighted"):
        grid.weighted(y_weights).mean(dim)


# --- alignment --------------------------------------------------------------


def test_weights_aligned_by_label(grid, y_weights):
    assert_allclose(
        grid.weighted(y_weights[::-1]).mean("y"), grid.weighted(y_weights).mean("y")
    )


@pytest.mark.parametrize("join", ["inner", "outer", "left", "right"])
def test_partial_overlap_uses_common_labels(grid, join):
    weights = da1([1.0, 3.0, 100.0], dim="y", coords={"y": [2, 3, 4]})
    with xr.set_options(arithmetic_join=join):
        result = grid.weighted(weights).mean("y")
    np.testing.assert_allclose(result, [1.75, 4.75])


def test_no_overlap_gives_nan(grid):
    weights = da1([1.0, 1.0], dim="y", coords={"y": [8, 9]})
    assert grid.weighted(weights).mean("y").isnull().all()


def test_exact_join_raises_on_mismatch(grid):
    weights = da1([1.0, 1.0], dim="y", coords={"y": [2, 3]})
    with xr.set_options(arithmetic_join="exact"):
        with pytest.raises(ValueError, match="cannot align"):
            grid.weighted(weights).mean("y")


def test_size_mismatch_without_index_raises():
    with pytest.raises(ValueError, match="conflicting dimension sizes"):
        da1([1.0, 2.0]).weighted(da1([1.0, 2.0, 3.0])).mean()


# --- weight validation ------------------------------------------------------


@pytest.mark.parametrize("weights", [[1.0, 2.0], np.array([1.0, 2.0]), 1.0])
def test_non_dataarray_weights_raise(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        da1([1.0, 2.0]).weighted(weights)


def test_nan_weights_raise_and_fillna_is_a_workaround():
    data, weights = da1([1.0, 2.0]), da1([1.0, np.nan])
    with pytest.raises(ValueError, match="cannot contain missing values"):
        data.weighted(weights)
    assert data.weighted(weights.fillna(0)).mean().item() == 1.0


# --- metadata ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("dim", "coords"),
    [
        ("y", {"x", "label", "scalar"}),
        ("x", {"y", "y_aux", "scalar"}),
        (None, {"scalar"}),
    ],
)
def test_name_and_coords(grid, y_weights, dim, coords):
    result = grid.weighted(y_weights).mean(dim)
    assert result.name == "temp"
    assert set(result.coords) == coords
    for name in coords:
        assert_equal(result[name].variable, grid[name].variable)


@pytest.mark.parametrize("option", ["default", True, False])
@pytest.mark.parametrize("keep_attrs", [True, False])
def test_explicit_keep_attrs(grid, y_weights, keep_attrs, option):
    with xr.set_options(keep_attrs=option):
        result = grid.weighted(y_weights).mean("y", keep_attrs=keep_attrs)
    assert result.attrs == ({"units": "K"} if keep_attrs else {})
    assert result["x"].attrs == ({"axis": "X"} if keep_attrs else {})


@pytest.mark.parametrize("option", [True, False])
def test_keep_attrs_unset_follows_global_option(grid, y_weights, option):
    with xr.set_options(keep_attrs=option):
        result = grid.weighted(y_weights).mean("y")
    assert result.attrs == ({"units": "K"} if option else {})


# --- dask -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("chunk_data", "chunk_weights"), [(True, True), (True, False), (False, True)]
)
def test_dask_is_lazy_and_matches_numpy(grid, y_weights, chunk_data, chunk_weights):
    dask = pytest.importorskip("dask")

    def forbid_compute(dsk, keys, **kwargs):
        raise AssertionError("computed eagerly")

    grid[0, 1] = np.nan
    expected = grid.weighted(y_weights).mean("y")
    data = grid.chunk(y=2) if chunk_data else grid
    weights = y_weights.chunk(y=1) if chunk_weights else y_weights

    with dask.config.set(scheduler=forbid_compute):
        result = data.weighted(weights).mean("y")
    assert result.chunks is not None
    assert_allclose(result.compute(), expected)


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask")
    result = da1([1.0, 2.0]).weighted(da1([1.0, np.nan]).chunk(x=1)).mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()


# --- known defects ----------------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="dot(bool, bool) is a logical any, so the weighted sum saturates at 1",
)
def test_bool_data_with_bool_weights():
    result = da1([True, True, False, False]).weighted(da1([True] * 4)).mean()
    assert result.item() == 0.5


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="sums are accumulated in the narrow input integer dtype and overflow",
)
@pytest.mark.parametrize(
    ("data", "weights", "expected"),
    [
        pytest.param(
            np.array([100, 100], "i1"), np.array([1, 1], "i1"), 100, id="int8-both"
        ),
        pytest.param(
            np.array([200, 200], "u1"), np.array([True, True]), 200, id="uint8-bool"
        ),
        pytest.param(
            np.array([1.0, 3.0]), np.array([100, 100], "i1"), 2, id="float-int8"
        ),
    ],
)
def test_small_integers_do_not_overflow(data, weights, expected):
    result = da1(data).weighted(da1(weights)).mean()
    assert result.item() == pytest.approx(expected)
