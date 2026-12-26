"""Tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are either worked out by hand or come from ``reference_mean``,
a plain-Python loop that shares no code with xarray's implementation.

Tests marked ``xfail(strict=True)`` assert the *correct* answer for cases where
the installed xarray silently returns a wrong one; they will start failing
(as XPASS) once xarray is fixed, at which point the marker should be removed.
"""

import itertools
import math

import numpy as np
import pytest

import xarray as xr
from xarray.testing import assert_allclose, assert_identical

NAN = np.nan


def reference_mean(data, weights, axes, skipna=True):
    """Weighted mean of same-shape arrays over ``axes``, one element at a time."""
    kept = [ax for ax in range(data.ndim) if ax not in axes]
    out = np.empty([data.shape[ax] for ax in kept])
    for out_idx in np.ndindex(*out.shape):
        numerator = denominator = 0.0
        for red_idx in itertools.product(*(range(data.shape[ax]) for ax in axes)):
            position = dict(zip(kept, out_idx)) | dict(zip(axes, red_idx))
            idx = tuple(position[ax] for ax in range(data.ndim))
            if math.isnan(data[idx]) and skipna:
                continue
            numerator += data[idx] * weights[idx]
            denominator += weights[idx]
        out[out_idx] = numerator / denominator if denominator != 0 else NAN
    return out


def mean_1d(data, weights, **kwargs):
    da = xr.DataArray(data, dims="x")
    return da.weighted(xr.DataArray(weights, dims="x")).mean("x", **kwargs)


@pytest.fixture
def da():
    return xr.DataArray(
        [[1.0, 2.0, 3.0], [4.0, 5.0, 9.0]],
        dims=("x", "y"),
        coords={
            "x": ("x", [10, 20], {"axis": "X"}),
            "y": [1, 2, 3],
            "x_label": ("x", ["a", "b"]),
            "y_label": ("y", ["p", "q", "r"]),
            "scalar": 5,
        },
        name="temperature",
        attrs={"units": "K"},
    )


@pytest.fixture
def weights_y():
    return xr.DataArray(
        [1.0, 1.0, 2.0],
        dims="y",
        coords={"y": [1, 2, 3]},
        name="area",
        attrs={"units": "m2"},
    )


# --- values -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("weights", "expected"),
    [
        ([1.0, 1.0, 1.0], 3.0),
        ([1.0, 2.0, 1.0], 2.75),
        ([0.0, 0.0, 4.0], 6.0),
        ([0.0, 3.0, 1.0], 3.0),
        ([0.25, 0.25, 0.5], 3.75),
        ([-1.0, 2.0, 1.0], 4.5),  # negative weights are not rejected
        ([-3.0, 1.0, 0.0], 0.5),  # ... nor is a negative total
        ([1, 2, 1], 2.75),
        ([True, False, True], 3.5),
    ],
)
def test_known_values(weights, expected):
    assert_allclose(mean_1d([1.0, 2.0, 6.0], weights), xr.DataArray(expected))


@pytest.mark.parametrize("factor", [1e-12, 0.5, 3, 1e12])
def test_scaling_weights_does_not_change_result(factor):
    weights = np.array([1.0, 2.0, 5.0])
    result = mean_1d([1.0, 2.0, 6.0], weights * factor)
    assert_allclose(result, xr.DataArray(35 / 8))


@pytest.mark.parametrize("skipna", [None, True, False])
@pytest.mark.parametrize("data", [[1.0, 2.0, 6.0], [1.0, NAN, 6.0], [NAN] * 3])
def test_equal_weights_match_unweighted_mean(data, skipna):
    plain = xr.DataArray(data, dims="x")
    if np.isnan(data).all() and skipna is not False:
        expected = xr.DataArray(NAN)  # avoids numpy's empty-slice warning
    else:
        expected = plain.mean("x", skipna=skipna)
    assert_allclose(mean_1d(data, [2.0] * 3, skipna=skipna), expected)


# --- missing data -----------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
@pytest.mark.parametrize(
    ("data", "weights", "expected"),
    [
        # the weight belonging to the NaN must leave the denominator too
        ([1.0, NAN, 3.0], [1.0, 2.0, 3.0], 2.5),
        ([NAN, NAN, 3.0], [1.0, 2.0, 3.0], 3.0),
        ([NAN, NAN, NAN], [1.0, 2.0, 3.0], NAN),
        # all remaining weight is zero once the NaN is dropped
        ([1.0, NAN, 3.0], [0.0, 2.0, 0.0], NAN),
    ],
)
def test_skips_nan_by_default(data, weights, expected, skipna):
    result = mean_1d(data, weights, skipna=skipna)
    assert_allclose(result, xr.DataArray(expected))


def test_skipna_false_propagates_nan_only_where_present():
    da = xr.DataArray([[1.0, NAN], [1.0, 4.0]], dims=("x", "y"))
    result = da.weighted(xr.DataArray([1.0, 2.0], dims="y")).mean("y", skipna=False)
    assert_allclose(result, xr.DataArray([NAN, 3.0], dims="x"))


def test_nan_masking_is_per_slice():
    da = xr.DataArray([[1.0, NAN, 3.0], [NAN, 2.0, 5.0]], dims=("x", "y"))
    result = da.weighted(xr.DataArray([1.0, 2.0, 1.0], dims="y")).mean("y")
    assert_allclose(result, xr.DataArray([2.0, 3.0], dims="x"))


@pytest.mark.parametrize("weights", [[0.0, 0.0], [1.0, -1.0], [0, 0], [False, False]])
def test_weights_summing_to_zero_give_nan(weights):
    # documented; a bare division would give inf for [1, -1]
    assert_identical(mean_1d([1.0, 2.0], weights), xr.DataArray(NAN))


def test_zero_total_weight_only_affects_its_slice():
    da = xr.DataArray([[1.0, 2.0], [3.0, 5.0]], dims=("x", "y"))
    weights = xr.DataArray([[0.0, 0.0], [1.0, 1.0]], dims=("x", "y"))
    result = da.weighted(weights).mean("y")
    assert_allclose(result, xr.DataArray([NAN, 4.0], dims="x"))


def test_empty_dimension_gives_nan():
    assert_identical(mean_1d(np.zeros(0), np.zeros(0)), xr.DataArray(NAN))


def test_infinite_value_is_not_treated_as_missing():
    assert mean_1d([1.0, np.inf], [1.0, 1.0]).item() == np.inf


# --- dimensions and broadcasting ----------------------------------------------


@pytest.mark.parametrize("dim", [None, ..., ("x", "y"), ["y", "x"]])
def test_reduce_all_dims(da, weights_y, dim):
    # rows weighted [1, 1, 2]: (1 + 2 + 6 + 4 + 5 + 18) / 8
    result = da.weighted(weights_y).mean(dim)
    assert result.dims == ()
    assert result.item() == pytest.approx(4.5)


def test_default_dim_reduces_everything(da, weights_y):
    assert_identical(da.weighted(weights_y).mean(), da.weighted(weights_y).mean(...))


@pytest.mark.parametrize("dim", ["y", ["y"], ("y",)])
def test_reduce_single_dim(da, weights_y, dim):
    result = da.weighted(weights_y).mean(dim)
    assert result.dims == ("x",)
    np.testing.assert_allclose(result, [2.25, 6.75])


def test_reduce_dim_absent_from_weights(da, weights_y):
    # weights are constant along x, so this is the ordinary mean
    result = da.weighted(weights_y).mean("x")
    assert result.dims == ("y",)
    np.testing.assert_allclose(result, [2.5, 3.5, 6.0])


def test_weights_with_extra_dim_kept_in_result():
    da = xr.DataArray([1.0, 2.0], dims="x")
    weights = xr.DataArray([[1.0, 2.0, 3.0], [3.0, 2.0, 1.0]], dims=("x", "z"))
    result = da.weighted(weights).mean("x")
    assert_allclose(result, xr.DataArray([1.75, 1.5, 1.25], dims="z"))


def test_reduce_dim_only_in_weights():
    da = xr.DataArray([1.0, NAN, 7.0], dims="x")
    weights = xr.DataArray([[1.0, 2.0], [3.0, 2.0], [0.0, 0.0]], dims=("x", "z"))
    result = da.weighted(weights).mean("z")
    assert_allclose(result, xr.DataArray([1.0, NAN, NAN], dims="x"))


def test_scalar_weight_broadcasts(da):
    assert_allclose(da.weighted(xr.DataArray(3.0)).mean("y"), da.mean("y"))


def test_zero_dimensional_data():
    result = xr.DataArray(3.0).weighted(xr.DataArray(2.0)).mean()
    assert_identical(result, xr.DataArray(3.0))


def test_empty_dim_list_reduces_nothing():
    da = xr.DataArray([1.0, 2.0, NAN], dims="x")
    result = da.weighted(xr.DataArray([4.0, 0.0, 1.0], dims="x")).mean([])
    assert_allclose(result, xr.DataArray([1.0, NAN, NAN], dims="x"))


@pytest.mark.parametrize("skipna", [True, False])
@pytest.mark.parametrize(
    "dims", [("a",), ("b",), ("c",), ("a", "c"), ("c", "b"), ("a", "b", "c")]
)
@pytest.mark.parametrize("weight_dims", [("a", "b", "c"), ("c", "a"), ("b",)])
def test_matches_reference(weight_dims, dims, skipna):
    rng = np.random.default_rng(0)
    sizes = {"a": 3, "b": 4, "c": 5}
    data = rng.normal(size=(3, 4, 5))
    data[rng.random(data.shape) < 0.2] = NAN
    da = xr.DataArray(data, dims=tuple(sizes))
    weights = xr.DataArray(
        rng.random([sizes[d] for d in weight_dims]), dims=weight_dims
    )
    full_weights = weights.broadcast_like(da).transpose(*da.dims).values
    axes = [da.dims.index(d) for d in dims]
    expected = reference_mean(data, full_weights, axes, skipna)

    result = da.weighted(weights).mean(dims, skipna=skipna)

    assert result.dims == tuple(d for d in da.dims if d not in dims)
    np.testing.assert_allclose(result.values, expected)


# --- alignment --------------------------------------------------------------


def test_weights_are_matched_by_label_not_position():
    da = xr.DataArray([1.0, 2.0, 6.0], dims="x", coords={"x": [0, 1, 2]})
    weights = xr.DataArray([3.0, 0.0, 1.0], dims="x", coords={"x": [2, 1, 0]})
    assert da.weighted(weights).mean().item() == pytest.approx(19 / 4)


def test_partial_overlap_uses_common_labels_only():
    da = xr.DataArray([1.0, 2.0, 3.0], dims="x", coords={"x": [0, 1, 2]})
    weights = xr.DataArray([1.0, 3.0, 50.0], dims="x", coords={"x": [1, 2, 3]})
    assert da.weighted(weights).mean().item() == pytest.approx(11 / 4)


def test_no_overlap_gives_nan():
    da = xr.DataArray([1.0, 2.0], dims="x", coords={"x": [0, 1]})
    weights = xr.DataArray([1.0, 1.0], dims="x", coords={"x": [5, 6]})
    assert np.isnan(da.weighted(weights).mean().item())


def test_exact_arithmetic_join_rejects_mismatched_labels():
    da = xr.DataArray([1.0, 2.0], dims="x", coords={"x": [0, 1]})
    weights = xr.DataArray([1.0, 1.0], dims="x", coords={"x": [1, 2]})
    with xr.set_options(arithmetic_join="exact"):
        with pytest.raises(ValueError, match="cannot align"):
            da.weighted(weights).mean()


@pytest.mark.parametrize("weights", [[1.0, 1.0], [1.0]])
def test_size_mismatch_without_labels_raises(weights):
    with pytest.raises(ValueError, match="conflicting dimension sizes"):
        mean_1d([1.0, 2.0, 3.0], weights)


# --- metadata -----------------------------------------------------------------


def test_name_and_coords(da, weights_y):
    result = da.weighted(weights_y).mean("y")
    assert result.name == "temperature"
    # everything depending on the reduced dimension is gone, the rest survives
    assert set(result.coords) == {"x", "x_label", "scalar"}
    for name in result.coords:
        assert_identical(result.coords[name].variable, da.coords[name].variable)


def test_keep_attrs_true(da, weights_y):
    result = da.weighted(weights_y).mean("y", keep_attrs=True)
    assert result.attrs == {"units": "K"}
    assert result.x.attrs == {"axis": "X"}


def test_keep_attrs_false(da, weights_y):
    result = da.weighted(weights_y).mean("y", keep_attrs=False)
    assert result.attrs == {}
    assert result.x.attrs == {}


@pytest.mark.parametrize(("option", "attrs"), [(True, {"units": "K"}), (False, {})])
def test_keep_attrs_global_option(da, weights_y, option, attrs):
    with xr.set_options(keep_attrs=option):
        assert da.weighted(weights_y).mean("y").attrs == attrs


@pytest.mark.parametrize("keep_attrs", [True, False])
def test_inputs_are_not_modified(da, weights_y, keep_attrs):
    da[0, 0] = NAN
    da_before, weights_before = da.copy(deep=True), weights_y.copy(deep=True)
    da.weighted(weights_y).mean("y", keep_attrs=keep_attrs)
    assert_identical(da, da_before)
    assert_identical(weights_y, weights_before)


# --- dtypes -------------------------------------------------------------------


@pytest.mark.parametrize("weights", [[1, 3], [1.0, 3.0]])
def test_integer_data_gives_float_result(weights):
    result = mean_1d([1, 2], weights)
    assert result.dtype == np.float64
    assert result.item() == pytest.approx(1.75)


def test_float32_is_preserved():
    result = mean_1d(np.array([1, 2], "f4"), np.array([1, 3], "f4"))
    assert result.dtype == np.float32
    assert result.item() == pytest.approx(1.75)


def test_complex_data_skips_nan():
    result = mean_1d([1 + 1j, NAN, 4 - 2j], [1.0, 5.0, 2.0])
    assert result.item() == pytest.approx(3 - 1j)


def test_object_data_skips_nan():
    result = mean_1d(np.array([1.0, NAN, 4.0], dtype=object), [1.0, 5.0, 2.0])
    assert float(result) == pytest.approx(3.0)


@pytest.mark.parametrize("weights", [[1.0, 1.0, 2.0], [1, 1, 2]])
def test_bool_data_gives_weighted_fraction(weights):
    assert mean_1d([True, True, False], weights).item() == pytest.approx(0.5)


@pytest.mark.xfail(
    strict=True,
    reason="numerator is dot(bool, bool), a logical 'any' rather than a count",
)
def test_bool_data_with_bool_weights():
    result = mean_1d([True, True, False, True], [True, True, True, False])
    assert result.item() == pytest.approx(2 / 3)


@pytest.mark.xfail(
    strict=True, reason="sums are accumulated in the small integer dtype and wrap"
)
@pytest.mark.parametrize(
    ("data", "weights"),
    [
        pytest.param([100.0] * 3, np.full(3, 100, "i1"), id="int8-weights"),
        pytest.param(np.full(3, 100, "i1"), np.ones(3, "i1"), id="int8-both"),
        pytest.param(np.full(3, 100, "i1"), [True] * 3, id="int8-data-bool-weights"),
    ],
)
def test_small_integers_do_not_overflow(data, weights):
    assert mean_1d(data, weights).item() == pytest.approx(100.0)


# --- invalid input --------------------------------------------------------------


@pytest.mark.parametrize("weights", [[1.0, 1.0], np.ones(2), 1.0])
def test_weights_must_be_dataarray(weights):
    with pytest.raises(ValueError, match="must be a DataArray"):
        xr.DataArray([1.0, 2.0], dims="x").weighted(weights)


def test_nan_in_weights_raises():
    # even where the data is missing as well
    with pytest.raises(ValueError, match="cannot contain missing values"):
        mean_1d([1.0, NAN], [1.0, NAN])


@pytest.mark.parametrize("dim", ["bad", ["x", "bad"]])
def test_unknown_dim_raises(da, weights_y, dim):
    with pytest.raises(ValueError, match=r"'bad'.*not found in DataArrayWeighted"):
        da.weighted(weights_y).mean(dim)


# --- dask -----------------------------------------------------------------------


@pytest.fixture
def no_compute():
    """Context manager that fails if dask computes anything inside it."""
    dask = pytest.importorskip("dask")

    def scheduler(*args, **kwargs):
        raise AssertionError("dask graph was computed eagerly")

    return lambda: dask.config.set(scheduler=scheduler)


@pytest.mark.parametrize("dim", ["x", "y", None])
@pytest.mark.parametrize(
    ("chunk_data", "chunk_weights"), [(True, True), (True, False), (False, True)]
)
def test_dask_is_lazy_and_matches_numpy(
    da, weights_y, no_compute, dim, chunk_data, chunk_weights
):
    da[0, 1] = NAN
    expected = da.weighted(weights_y).mean(dim)
    lazy_da = da.chunk(x=1, y=2) if chunk_data else da
    lazy_weights = weights_y.chunk(y=1) if chunk_weights else weights_y

    with no_compute():
        result = lazy_da.weighted(lazy_weights).mean(dim)

    assert result.chunks is not None
    assert_allclose(result.compute(), expected)


def test_dask_nan_weights_raise_only_on_compute(no_compute):
    da = xr.DataArray([1.0, 2.0], dims="x").chunk(x=1)
    weights = xr.DataArray([1.0, NAN], dims="x").chunk(x=1)
    with no_compute():
        result = da.weighted(weights).mean("x")
    with pytest.raises(ValueError, match="cannot contain missing values"):
        result.compute()
