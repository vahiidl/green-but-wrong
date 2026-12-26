"""Tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are written by hand or come from ``reference_mean``, a plain
Python loop that shares no code with xarray. Tests marked ``xfail(strict=True)``
describe correct behaviour that the installed xarray does not deliver; they
will start failing, as a prompt to remove the marker, once it is fixed.
"""

import itertools

import numpy as np
import pytest

import xarray as xr
from xarray.testing import assert_allclose, assert_identical


def reference_mean(data, weights, axes, skipna=True):
    """Weighted mean of ``data`` over ``axes``; ``weights`` has the same shape."""
    kept = [ax for ax in range(data.ndim) if ax not in axes]
    out = np.empty([data.shape[ax] for ax in kept])
    for kept_index in np.ndindex(*out.shape):
        total = norm = 0.0
        for reduced_index in itertools.product(*(range(data.shape[a]) for a in axes)):
            index = [0] * data.ndim
            for ax, i in zip(kept, kept_index, strict=True):
                index[ax] = i
            for ax, i in zip(axes, reduced_index, strict=True):
                index[ax] = i
            value, weight = data[tuple(index)], weights[tuple(index)]
            if skipna and np.isnan(value):
                continue
            total += value * weight
            norm += weight
        out[kept_index] = total / norm if norm != 0 else np.nan
    return out


@pytest.fixture
def da():
    """2 x 3 array: [[0, 1, 2], [3, 4, 5]]."""
    return xr.DataArray(
        np.arange(6.0).reshape(2, 3),
        dims=("x", "y"),
        coords={
            "x": [10, 20],
            "y": [1, 2, 3],
            "label": ("x", ["a", "b"]),
            "scalar": 5,
        },
        name="temperature",
        attrs={"units": "K"},
    )


@pytest.fixture
def wy():
    return xr.DataArray([1.0, 2.0, 5.0], dims="y", coords={"y": [1, 2, 3]})


# --- values -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("weights", "expected"),
    [
        pytest.param([1.0, 1.0, 1.0], 7 / 3, id="equal"),
        pytest.param([1.0, 2.0, 5.0], 25 / 8, id="unequal"),
        pytest.param([0.125, 0.25, 0.625], 25 / 8, id="normalised"),
        pytest.param([1, 2, 5], 25 / 8, id="integer"),
        pytest.param([0.0, 1.0, 0.0], 2.0, id="single-nonzero"),
        pytest.param([3.0, -1.0, 0.0], 0.5, id="negative"),
        pytest.param([True, False, True], 2.5, id="bool"),
    ],
)
def test_1d_values(weights, expected):
    data = xr.DataArray([1.0, 2.0, 4.0], dims="x")
    result = data.weighted(xr.DataArray(weights, dims="x")).mean("x")
    assert_allclose(result, xr.DataArray(expected))


@pytest.mark.parametrize("weights", [[0.0, 0.0], [1.0, -1.0], [False, False]])
def test_weights_summing_to_zero_give_nan(weights):
    data = xr.DataArray([1.0, 2.0], dims="x")
    result = data.weighted(xr.DataArray(weights, dims="x")).mean()
    assert_identical(result, xr.DataArray(np.nan))


def test_zero_weight_sum_only_affects_its_own_slice(da):
    weights = xr.DataArray([[0.0, 0.0, 0.0], [1.0, 0.0, 1.0]], dims=("x", "y"))
    result = da.weighted(weights).mean("y")
    np.testing.assert_array_equal(result, [np.nan, 4.0])


def test_empty_gives_nan():
    data = xr.DataArray(np.empty(0), dims="x")
    assert np.isnan(data.weighted(xr.ones_like(data)).mean().item())


@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize("dim", ["a", "b", ("a", "c"), ("a", "b", "c")])
def test_matches_reference(dim, skipna):
    rng = np.random.default_rng(0)
    values = rng.normal(size=(3, 4, 5))
    values[rng.random(values.shape) < 0.15] = np.nan
    values[0, 1, :] = np.nan
    weights = rng.random(values.shape)
    dims = ("a", "b", "c")

    result = (
        xr.DataArray(values, dims=dims)
        .weighted(xr.DataArray(weights, dims=dims))
        .mean(dim, skipna=skipna)
    )

    axes = [dims.index(d) for d in ([dim] if isinstance(dim, str) else dim)]
    assert result.dims == tuple(d for i, d in enumerate(dims) if i not in axes)
    np.testing.assert_allclose(
        result.values, reference_mean(values, weights, axes, skipna)
    )


# --- missing data -----------------------------------------------------------


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [({}, 2.5), ({"skipna": None}, 2.5), ({"skipna": True}, 2.5), ({"skipna": False}, np.nan)],
    ids=["default", "None", "True", "False"],
)
def test_skipna(kwargs, expected):
    # The NaN's weight must leave the denominator too: (1*1 + 3*3) / (1 + 3)
    data = xr.DataArray([1.0, np.nan, 3.0], dims="x")
    weights = xr.DataArray([1.0, 10.0, 3.0], dims="x")
    result = data.weighted(weights).mean("x", **kwargs)
    assert_allclose(result, xr.DataArray(expected))


@pytest.mark.parametrize("skipna", [None, True, False])
def test_all_nan_data_gives_nan(skipna):
    data = xr.DataArray([np.nan, np.nan], dims="x")
    result = data.weighted(xr.ones_like(data)).mean(skipna=skipna)
    assert np.isnan(result.item())


def test_only_zero_weighted_values_are_valid():
    data = xr.DataArray([np.nan, 2.0], dims="x")
    result = data.weighted(xr.DataArray([1.0, 0.0], dims="x")).mean()
    assert np.isnan(result.item())


def test_nan_mask_is_applied_per_slice(da, wy):
    # The same 1-D weights need a different denominator in each row
    result = da.where(da != 1).weighted(wy).mean("y")
    np.testing.assert_allclose(result, [10 / 6, (3 + 8 + 25) / 8])


# --- dimensions, broadcasting and alignment -----------------------------------


@pytest.mark.parametrize("dim", [None, ..., ["x", "y"], ("y", "x")])
def test_reduce_all_dims(da, wy, dim):
    result = da.weighted(wy).mean(dim)
    assert result.dims == ()
    # y-means are 1.5, 2.5, 3.5
    assert result.item() == pytest.approx((1.5 + 5.0 + 17.5) / 8)


def test_dim_defaults_to_all(da, wy):
    assert_identical(da.weighted(wy).mean(), da.weighted(wy).mean(...))


def test_reduce_dim_absent_from_weights(da, wy):
    # Weights are constant along x, so they cancel
    result = da.weighted(wy).mean("x")
    assert result.dims == ("y",)
    np.testing.assert_allclose(result, [1.5, 2.5, 3.5])


def test_empty_dim_list_reduces_nothing(da, wy):
    result = da.weighted(wy).mean([])
    assert result.dims == da.dims
    np.testing.assert_allclose(result, da)


def test_extra_weight_dim_is_kept(da):
    weights = xr.DataArray(
        [[1.0, 0.0], [1.0, 1.0]], dims=("z", "x"), coords={"z": [0, 1]}
    )
    result = da.weighted(weights).mean("x")
    assert set(result.dims) == {"y", "z"}
    np.testing.assert_allclose(
        result.transpose("z", "y"), [[0.0, 1.0, 2.0], [1.5, 2.5, 3.5]]
    )
    np.testing.assert_array_equal(result["z"], [0, 1])


def test_extra_weight_dim_can_be_reduced(da):
    weights = xr.DataArray([1.0, 3.0], dims="z")
    result = da.weighted(weights).mean("z")
    assert result.dims == da.dims
    np.testing.assert_allclose(result, da)


def test_transposed_weights(da):
    weights = xr.DataArray([[1.0, 2.0, 5.0], [3.0, 1.0, 0.0]], dims=("x", "y"))
    expected = da.weighted(weights).mean("x")
    np.testing.assert_allclose(expected, [9 / 4, 6 / 3, 2.0])
    assert_allclose(da.weighted(weights.T).mean("x"), expected)


def test_weights_are_matched_by_label():
    data = xr.DataArray([1.0, 2.0, 4.0], dims="x", coords={"x": [0, 1, 2]})
    weights = xr.DataArray([5.0, 2.0, 1.0], dims="x", coords={"x": [2, 1, 0]})
    assert data.weighted(weights).mean().item() == pytest.approx(25 / 8)


def test_partially_overlapping_labels_use_intersection():
    data = xr.DataArray([1.0, 2.0, 4.0], dims="x", coords={"x": [0, 1, 2]})
    weights = xr.DataArray([1.0, 3.0, 100.0], dims="x", coords={"x": [1, 2, 3]})
    assert data.weighted(weights).mean().item() == pytest.approx(14 / 4)


def test_disjoint_labels_give_nan():
    data = xr.DataArray([1.0, 2.0], dims="x", coords={"x": [0, 1]})
    weights = xr.DataArray([1.0, 1.0], dims="x", coords={"x": [8, 9]})
    assert np.isnan(data.weighted(weights).mean().item())


# --- metadata -----------------------------------------------------------------


def test_name_and_coords(da, wy):
    result = da.weighted(wy).mean("y")
    expected = xr.DataArray(
        [(0 + 2 + 10) / 8, (3 + 8 + 25) / 8],
        dims="x",
        coords={"x": [10, 20], "label": ("x", ["a", "b"]), "scalar": 5},
        name="temperature",
    )
    assert_allclose(result, expected)
    assert result.name == "temperature"
    assert set(result.coords) == {"x", "label", "scalar"}


@pytest.mark.parametrize("keep_attrs", [True, False])
@pytest.mark.parametrize("via_option", [True, False])
def test_keep_attrs(da, wy, keep_attrs, via_option):
    wy.attrs = {"source": "weights"}
    if via_option:
        with xr.set_options(keep_attrs=keep_attrs):
            result = da.weighted(wy).mean("y")
    else:
        result = da.weighted(wy).mean("y", keep_attrs=keep_attrs)
    assert result.attrs == ({"units": "K"} if keep_attrs else {})


def test_inputs_are_not_modified(da, wy):
    da = da.where(da != 1)
    da_before, wy_before = da.copy(deep=True), wy.copy(deep=True)
    da.weighted(wy).mean("y", keep_attrs=False)
    assert_identical(da, da_before)
    assert_identical(wy, wy_before)


# --- dtypes -------------------------------------------------------------------


def test_integer_data_gives_float():
    data = xr.DataArray([1, 2], dims="x")
    result = data.weighted(xr.DataArray([1, 3], dims="x")).mean()
    assert result.dtype.kind == "f"
    assert result.item() == 1.75


def test_float32_is_preserved():
    data = xr.DataArray(np.array([1, 2], dtype="float32"), dims="x")
    result = data.weighted(xr.DataArray(np.array([1, 3], "float32"), dims="x")).mean()
    assert result.dtype == np.float32
    assert result.item() == 1.75


def test_complex_data_skips_nan():
    data = xr.DataArray([1 + 1j, np.nan, 3], dims="x")
    result = data.weighted(xr.DataArray([1.0, 7.0, 3.0], dims="x")).mean()
    assert result.item() == pytest.approx(2.5 + 0.25j)


def test_object_data_skips_none():
    data = xr.DataArray(np.array([1.0, None, 3.0], dtype=object), dims="x")
    result = data.weighted(xr.DataArray([1.0, 7.0, 3.0], dims="x")).mean()
    assert float(result) == pytest.approx(2.5)


def test_bool_data_with_integer_weights():
    data = xr.DataArray([True, True, False], dims="x")
    result = data.weighted(xr.DataArray([1, 2, 3], dims="x")).mean()
    assert result.item() == pytest.approx(0.5)


@pytest.mark.xfail(
    strict=True,
    reason="xarray bug: the numerator is a bool dot product, so it saturates at 1",
)
def test_bool_data_with_bool_weights():
    data = xr.DataArray([True, True, False], dims="x")
    result = data.weighted(xr.ones_like(data)).mean()
    assert result.item() == pytest.approx(2 / 3)


@pytest.mark.xfail(
    strict=True, reason="xarray bug: the sum of narrow integer weights overflows"
)
def test_narrow_integer_weights_do_not_overflow():
    data = xr.DataArray([1.0, 1.0], dims="x")
    weights = xr.DataArray(np.array([100, 100], dtype="int8"), dims="x")
    assert data.weighted(weights).mean().item() == pytest.approx(1.0)


@pytest.mark.xfail(
    strict=True, reason="xarray bug: the weighted sum of narrow integer data overflows"
)
def test_narrow_integer_data_does_not_overflow():
    data = xr.DataArray(np.array([100, 100], dtype="int8"), dims="x")
    weights = xr.DataArray([True, True], dims="x")
    assert data.weighted(weights).mean().item() == pytest.approx(100.0)


# --- errors -------------------------------------------------------------------


@pytest.mark.parametrize("weights", [[1.0, 2.0, 5.0], np.ones(3)], ids=["list", "numpy"])
def test_weights_must_be_dataarray(da, weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        da.weighted(weights)


def test_nan_weights_raise(da, wy):
    with pytest.raises(ValueError, match="cannot contain missing values"):
        da.weighted(wy.where(wy != 2))


@pytest.mark.parametrize("dim", ["missing", ["x", "missing"]])
def test_unknown_dim_raises(da, wy, dim):
    with pytest.raises(ValueError, match="missing.*not found in DataArrayWeighted"):
        da.weighted(wy).mean(dim)


def test_size_mismatch_without_labels_raises():
    data = xr.DataArray([1.0, 2.0], dims="x")
    with pytest.raises(ValueError, match="conflicting dimension sizes"):
        data.weighted(xr.DataArray([1.0, 2.0, 3.0], dims="x")).mean()


# --- dask ---------------------------------------------------------------------


@pytest.mark.parametrize("chunk_weights", [True, False])
@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize("dim", ["x", "y", None])
def test_dask_is_lazy_and_matches_numpy(da, wy, dim, skipna, chunk_weights):
    dask_array = pytest.importorskip("dask.array")
    da = da.where(da != 1)
    weights = wy.chunk(y=2) if chunk_weights else wy

    result = da.chunk(x=1, y=2).weighted(weights).mean(dim, skipna=skipna)

    assert isinstance(result.data, dask_array.Array)
    assert_allclose(result.compute(), da.weighted(wy).mean(dim, skipna=skipna))


def test_dask_nan_weights_raise_on_compute(da, wy):
    pytest.importorskip("dask.array")
    result = da.weighted(wy.where(wy != 2).chunk()).mean("y")  # must not raise yet
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()
