"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are either worked out by hand or come from ``reference_mean``,
which uses exact rational arithmetic and no xarray/numpy reductions, so it can
neither overflow nor round.  A NaN datum must drop out of both the numerator and
the sum of weights unless ``skipna=False``.
"""

import itertools
import math
from fractions import Fraction

import numpy as np
import pandas as pd
import pytest
import xarray as xr
from hypothesis import given, settings
from hypothesis import strategies as st


def reference_mean(data, weights, axis=None):
    """Exact sum(w*x)/sum(w) over valid x; ``weights`` broadcasts numpy-style."""
    data = np.asarray(data)
    weights = np.broadcast_to(weights, data.shape)
    axes = range(data.ndim) if axis is None else np.atleast_1d(axis)
    axes = {a % data.ndim for a in axes}
    kept = [a for a in range(data.ndim) if a not in axes]
    out = np.empty([data.shape[a] for a in kept])
    for idx in itertools.product(*(range(n) for n in out.shape)):
        sel = [slice(None)] * data.ndim
        for a, i in zip(kept, idx):
            sel[a] = i
        num = den = Fraction(0)
        for x, w in zip(data[tuple(sel)].ravel().tolist(),
                        weights[tuple(sel)].ravel().tolist()):
            if not math.isnan(x):
                num += Fraction(x) * Fraction(w)
                den += Fraction(w)
        out[idx] = float(num / den) if den else np.nan
    return out


@pytest.fixture
def field():
    """Temperature-like (time, lat, lon) field with scattered missing values."""
    rng = np.random.default_rng(42)
    data = 280 + 15 * rng.normal(size=(4, 6, 5))
    data[rng.random(data.shape) < 0.2] = np.nan
    return xr.DataArray(
        data,
        dims=("time", "lat", "lon"),
        coords={
            "time": pd.date_range("2001-01-01", periods=4),
            "lat": np.linspace(-75, 75, 6),
            "lon": np.arange(5) * 72.0,
        },
    )


@pytest.fixture
def coslat(field):
    return np.cos(np.deg2rad(field.lat))


# --- basic definition -------------------------------------------------------


def test_hand_computed():
    da = xr.DataArray([1.0, 2.0, 4.0], dims="x")
    w = xr.DataArray([1.0, 2.0, 5.0], dims="x")
    result = da.weighted(w).mean("x")
    assert result.dims == ()
    assert result.item() == pytest.approx(25 / 8)


def test_equal_weights_match_plain_mean(field):
    w = xr.full_like(field.lat, 0.3)
    xr.testing.assert_allclose(
        field.weighted(w).mean(("lat", "lon")), field.mean(("lat", "lon"))
    )


def test_integer_weights_act_as_repeat_counts():
    values, counts = np.array([1.5, -2.0, 7.0]), np.array([3, 1, 4])
    result = xr.DataArray(values, dims="x").weighted(
        xr.DataArray(counts, dims="x")
    ).mean()
    assert result.item() == pytest.approx(np.repeat(values, counts).mean())


@pytest.mark.parametrize("scale", [1e-200, 1e-12, 1e12, 1e200])
def test_rescaling_weights_changes_nothing(field, coslat, scale):
    xr.testing.assert_allclose(
        field.weighted(coslat * scale).mean(), field.weighted(coslat).mean()
    )


def test_seasonal_mean_weighted_by_month_length():
    time = pd.date_range("2000-01-01", periods=3, freq="MS")  # leap year
    da = xr.DataArray([1.0, 2.0, 3.0], dims="time", coords={"time": time})
    result = da.weighted(da.time.dt.days_in_month).mean("time")
    assert result.item() == pytest.approx((31 * 1 + 29 * 2 + 31 * 3) / 91)


@settings(deadline=None, max_examples=100)
@given(
    st.lists(
        st.tuples(
            st.one_of(st.just(math.nan), st.floats(-1e6, 1e6)),
            st.one_of(st.just(0.0), st.floats(1e-3, 1e3)),
        ),
        min_size=1,
        max_size=30,
    )
)
def test_matches_exact_reference(pairs):
    x, w = np.array(pairs).T
    result = xr.DataArray(x, dims="x").weighted(xr.DataArray(w, dims="x")).mean()
    # atol covers cancellation between data of opposite sign
    np.testing.assert_allclose(
        result, reference_mean(x, w), rtol=1e-12, atol=1e-7, equal_nan=True
    )


# --- dimensions and broadcasting --------------------------------------------


@pytest.mark.parametrize(
    "dim, axis",
    [
        ("lat", 1),
        ("lon", 2),  # not a dimension of the weights
        ("time", 0),  # not a dimension of the weights
        (("lat", "lon"), (1, 2)),
        (("time", "lon"), (0, 2)),
        (None, None),
        (..., None),
    ],
)
def test_latitude_weights_over_dims(field, coslat, dim, axis):
    result = field.weighted(coslat).mean(dim)
    expected = reference_mean(field, coslat.values[:, None], axis)
    np.testing.assert_allclose(result, expected, rtol=1e-12)
    for name in result.dims:
        xr.testing.assert_equal(result[name], field[name])


def test_weights_matched_by_dimension_name(field):
    """Cell areas stored as (lon, lat) must still pair with (time, lat, lon)."""
    area = xr.DataArray(
        np.random.default_rng(1).uniform(1, 9, (5, 6)), dims=("lon", "lat")
    )
    result = field.weighted(area).mean(("lat", "lon"))
    np.testing.assert_allclose(
        result, reference_mean(field, area.values.T, (1, 2)), rtol=1e-12
    )


def test_weights_with_extra_dimension():
    """e.g. several region masks applied to one field."""
    da = xr.DataArray([1.0, 3.0, np.nan], dims="x")
    masks = xr.DataArray([[1.0, 1, 1], [1, 3, 0], [0, 0, 1]], dims=("region", "x"))
    result = da.weighted(masks).mean("x")
    assert result.dims == ("region",)
    np.testing.assert_allclose(result, [2.0, 2.5, np.nan])
    # reducing over everything: (1 + 3 + 1 + 9) / (1 + 1 + 1 + 3)
    assert da.weighted(masks).mean().item() == pytest.approx(14 / 6)


# --- missing values and zero weights ----------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_removed_from_both_sums(skipna):
    da = xr.DataArray([1.0, np.nan, 5.0], dims="x")
    w = xr.DataArray([1.0, 10.0, 3.0], dims="x")
    assert da.weighted(w).mean(skipna=skipna).item() == pytest.approx(4.0)


def test_skipna_false_propagates_nan_only_where_present():
    da = xr.DataArray([[1.0, np.nan], [1.0, 5.0]], dims=("t", "x"))
    w = xr.DataArray([1.0, 3.0], dims="x")
    np.testing.assert_allclose(da.weighted(w).mean("x", skipna=False), [np.nan, 4.0])


def test_all_missing_slice_is_nan_not_zero():
    da = xr.DataArray([[np.nan, np.nan], [1.0, 5.0]], dims=("t", "x"))
    w = xr.DataArray([1.0, 3.0], dims="x")
    np.testing.assert_allclose(da.weighted(w).mean("x"), [np.nan, 4.0])


def test_zero_total_weight_is_nan():
    da = xr.DataArray([1.0, 2.0, np.nan], dims="x")
    assert np.isnan(da.weighted(xr.zeros_like(da)).mean())
    # the only nonzero weight sits on a missing value
    assert np.isnan(da.weighted(xr.DataArray([0.0, 0, 1], dims="x")).mean())


def test_zero_weight_excludes_value():
    da = xr.DataArray([1.0, 1e10, 3.0], dims="x")
    w = xr.DataArray([1.0, 0.0, 1.0], dims="x")
    assert da.weighted(w).mean().item() == 2.0


def test_nan_weights_rejected():
    da = xr.DataArray([1.0, 2.0], dims="x")
    with pytest.raises(ValueError, match="missing values"):
        da.weighted(xr.DataArray([1.0, np.nan], dims="x"))


# --- alignment --------------------------------------------------------------


def test_reversed_coordinate_is_aligned_by_label(field, coslat):
    w = coslat + xr.DataArray(np.arange(6.0), dims="lat")  # make it asymmetric
    xr.testing.assert_allclose(
        field.weighted(w.isel(lat=slice(None, None, -1))).mean("lat"),
        field.weighted(w).mean("lat"),
    )


def test_partial_overlap_uses_common_labels_in_both_sums():
    da = xr.DataArray([1.0, 2.0, 3.0, 4.0], dims="x", coords={"x": [0, 1, 2, 3]})
    w = xr.DataArray([1.0, 3.0, 50.0], dims="x", coords={"x": [1, 2, 9]})
    assert da.weighted(w).mean().item() == pytest.approx((2 + 9) / 4)


# --- dtypes -----------------------------------------------------------------


def test_boolean_mask_selects_values():
    da = xr.DataArray([1.0, 2.0, 6.0, np.nan], dims="x")
    mask = xr.DataArray([True, False, True, True], dims="x")
    assert da.weighted(mask).mean().item() == pytest.approx(3.5)


@pytest.mark.parametrize("weight_dtype", [bool, "int64", "float64"])
def test_boolean_data_gives_weighted_fraction(weight_dtype):
    """Fraction of selected cells where a condition holds (2 of 4)."""
    event = xr.DataArray([True, False, True, False, True], dims="x")
    mask = xr.DataArray(np.array([1, 1, 1, 1, 0], dtype=weight_dtype), dims="x")
    assert event.weighted(mask).mean().item() == pytest.approx(0.5)


@pytest.mark.parametrize("weight_dtype", ["int8", "uint8", "int16", "int32"])
def test_small_integer_mask_over_many_cells(weight_dtype):
    """0/1 land masks are commonly stored as int8; 300 cells are selected."""
    values = np.arange(400.0)
    mask = (values < 300).astype(weight_dtype)
    result = xr.DataArray(values, dims="x").weighted(
        xr.DataArray(mask, dims="x")
    ).mean()
    assert result.item() == pytest.approx(149.5)


def test_int32_cell_areas():
    """Areas in m2 fit in int32 individually, their total does not."""
    area = xr.DataArray(np.array([10**9, 10**9, 2 * 10**9], dtype="int32"), dims="x")
    da = xr.DataArray([1.0, 2.0, 3.0], dims="x")
    assert da.weighted(area).mean().item() == pytest.approx(2.25)


@pytest.mark.parametrize("weight_dtype", [bool, "same", "int64", "float64"])
@pytest.mark.parametrize(
    "dtype, values",
    [
        ("uint8", [200, 210, 250]),  # image intensities
        ("int16", [28000, 29000, 30000]),  # packed temperatures
        ("int32", [2_000_000_000, 2_000_000_100, 2_000_000_200]),
    ],
)
def test_integer_data(dtype, values, weight_dtype):
    da = xr.DataArray(np.array(values, dtype=dtype), dims="x")
    w = np.ones(3, dtype=dtype if weight_dtype == "same" else weight_dtype)
    result = da.weighted(xr.DataArray(w, dims="x")).mean()
    assert result.item() == pytest.approx(sum(values) / 3, rel=1e-6)


def test_float16_data_with_boolean_mask():
    """The mean is representable even though the float16 sum is not.

    ``np.mean`` returns 300 here by accumulating in higher precision.
    """
    da = xr.DataArray(np.full(1000, 300, dtype="float16"), dims="x")
    mask = xr.DataArray(np.ones(1000, dtype=bool), dims="x")
    assert da.weighted(mask).mean().item() == pytest.approx(300, rel=1e-3)


def test_float32_large_grid():
    rng = np.random.default_rng(0)
    lat = np.linspace(-89.75, 89.75, 360)
    data = (280 + 10 * rng.normal(size=(360, 720))).astype("float32")
    w = np.cos(np.deg2rad(lat)).astype("float32")
    result = xr.DataArray(data, dims=("lat", "lon")).weighted(
        xr.DataArray(w, dims="lat")
    ).mean()
    expected = math.fsum(
        (data.astype("float64") * w.astype("float64")[:, None]).ravel()
    ) / math.fsum(np.repeat(w.astype("float64"), 720))
    assert result.item() == pytest.approx(expected, rel=1e-5)


def test_complex_data():
    da = xr.DataArray([1 + 1j, 3 - 2j, complex(np.nan, 0)], dims="x")
    w = xr.DataArray([1.0, 3.0, 5.0], dims="x")
    assert da.weighted(w).mean().item() == pytest.approx((10 - 5j) / 4)


# --- dask and side effects --------------------------------------------------


@pytest.mark.parametrize("dim", ["lat", ("lat", "lon"), None])
def test_dask_matches_numpy(field, coslat, dim):
    lazy = field.chunk(time=3, lat=4, lon=2).weighted(coslat.chunk(lat=5)).mean(dim)
    assert lazy.chunks is not None
    xr.testing.assert_allclose(lazy.compute(), field.weighted(coslat).mean(dim))


def test_inputs_not_modified(field, coslat):
    data, weights = field.copy(deep=True), coslat.copy(deep=True)
    field.weighted(coslat).mean()
    xr.testing.assert_identical(field, data)
    xr.testing.assert_identical(coslat, weights)
