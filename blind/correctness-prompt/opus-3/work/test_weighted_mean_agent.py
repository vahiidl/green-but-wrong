"""Numerical correctness tests for ``DataArray.weighted(weights).mean(...)``.

Expected values are worked by hand, or come from ``reference_mean``: a slow
pure-Python implementation of ``sum(w * x) / sum(w)`` that shares no code with
xarray (exactly rounded summation, unbounded integers).
"""

import math

import numpy as np
import pandas as pd
import pytest
import xarray as xr

NAN = np.nan


def da(values, dims="x", **kwargs):
    return xr.DataArray(values, dims=dims, **kwargs)


def reference_mean(values, weights):
    """Weighted mean of equal-shape arrays, skipping NaN values."""
    values, weights = np.asarray(values), np.asarray(weights)
    assert values.shape == weights.shape
    pairs = [
        (float(v), float(w))
        for v, w in zip(values.ravel().tolist(), weights.ravel().tolist())
        if not math.isnan(v)
    ]
    total = math.fsum(w for _, w in pairs)
    return math.fsum(v * w for v, w in pairs) / total if total else NAN


def check(result, expected, rtol=1e-12):
    np.testing.assert_allclose(result.values, expected, rtol=rtol, atol=1e-14)


# --------------------------------------------------------------------------
# Definition and mathematical properties
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "values, weights, expected",
    [
        ([1.0, 2.0], [1.0, 3.0], 1.75),
        ([1.0, 2.0, 3.0], [0.2, 0.3, 0.5], 2.3),  # already normalised
        ([1.0, 2.0, 100.0], [1.0, 1.0, 0.0], 1.5),  # zero weight excludes
        ([5.0], [0.1], 5.0),
        ([-1.0, 1.0], [1.0, 3.0], 0.5),
        ([1.0, 2.0, 4.0], [1.0, 2.0, -1.0], 0.5),  # negative weight
    ],
)
def test_hand_computed(values, weights, expected):
    check(da(values).weighted(da(weights)).mean(), expected)


@pytest.fixture
def random_xy():
    rng = np.random.default_rng(42)
    return rng.normal(10, 5, (6, 7)), rng.uniform(0.1, 2, (6, 7))


def test_matches_reference_full_and_per_axis(random_xy):
    v, w = random_xy
    weighted = da(v, ("x", "y")).weighted(da(w, ("x", "y")))
    check(weighted.mean(), reference_mean(v, w))
    check(weighted.mean("x"), [reference_mean(v[:, j], w[:, j]) for j in range(7)])
    check(weighted.mean("y"), [reference_mean(v[i], w[i]) for i in range(6)])


def test_equal_weights_give_plain_mean(random_xy):
    v, _ = random_xy
    x = da(v, ("x", "y"))
    check(x.weighted(xr.full_like(x, 0.3)).mean("x"), v.mean(axis=0))


@pytest.mark.parametrize("scale", [1e-30, 1e-3, 7.0, 1e30])
def test_invariant_to_weight_scale(random_xy, scale):
    v, w = random_xy
    result = da(v, ("x", "y")).weighted(da(w * scale, ("x", "y"))).mean("y")
    check(result, [reference_mean(v[i], w[i]) for i in range(6)])


def test_linear_in_data(random_xy):
    v, w = random_xy
    x, weights = da(v, ("x", "y")), da(w, ("x", "y"))
    # e.g. Celsius -> Fahrenheit before or after averaging
    check(
        (1.8 * x + 32).weighted(weights).mean("x"),
        1.8 * x.weighted(weights).mean("x").values + 32,
    )


def test_integer_weights_equal_repetition():
    v, counts = np.array([1.5, 2.5, 7.0]), np.array([3, 1, 2])
    check(da(v).weighted(da(counts)).mean(), np.repeat(v, counts).mean())


# --------------------------------------------------------------------------
# Missing data and zero weights
# --------------------------------------------------------------------------


@pytest.mark.parametrize("skipna", [None, True])
def test_nan_removed_from_numerator_and_denominator(skipna):
    result = da([1.0, NAN, 3.0]).weighted(da([1.0, 2.0, 3.0])).mean(skipna=skipna)
    check(result, 2.5)  # (1*1 + 3*3) / (1 + 3), not / 6


def test_skipna_false_propagates_only_in_affected_slices():
    x = da([[1.0, NAN], [3.0, 4.0]], ("x", "y"))
    check(x.weighted(da([1.0, 3.0])).mean("x", skipna=False), [2.5, NAN])


def test_denominator_is_per_slice_when_nans_differ():
    x = da([[1.0, NAN, NAN], [2.0, 2.0, NAN], [6.0, 5.0, NAN]], ("x", "y"))
    result = x.weighted(da([1.0, 2.0, 1.0])).mean("x")
    check(result, [11 / 4, 9 / 3, NAN])


def test_multidim_nan_mean_is_not_mean_of_means():
    x = da([[1.0, NAN], [3.0, 5.0]], ("x", "y"))
    result = x.weighted(da([1.0, 2.0])).mean(("x", "y"))
    check(result, (1 + 6 + 10) / (1 + 2 + 2))


@pytest.mark.parametrize(
    "values, weights",
    [
        ([1.0, 2.0], [0.0, 0.0]),
        ([NAN, NAN], [1.0, 2.0]),
        ([NAN, 2.0], [1.0, 0.0]),  # the only weighted value is missing
        ([1.0, 2.0], [1.0, -1.0]),  # weights cancel exactly
    ],
)
def test_undefined_mean_is_nan(values, weights):
    assert np.isnan(da(values).weighted(da(weights)).mean().item())


def test_nan_weights_rejected_and_fillna_works():
    x, w = da([1.0, 2.0, 3.0]), da([1.0, NAN, 1.0])
    with pytest.raises(ValueError, match="cannot contain missing values"):
        x.weighted(w)
    check(x.weighted(w.fillna(0)).mean(), 2.0)


# --------------------------------------------------------------------------
# Dimensions, broadcasting and alignment
# --------------------------------------------------------------------------


@pytest.mark.parametrize("dim", [None, ..., ("x", "y"), ["y", "x"]])
def test_all_dims_spellings(dim):
    x = da([[0.0, 1.0, 2.0], [3.0, 4.0, 5.0]], ("x", "y"))
    check(x.weighted(da([1.0, 3.0])).mean(dim), 3.25)


def test_reducing_dim_absent_from_weights():
    # Weights are constant along y, so this is the plain mean over y.
    x = da([[0.0, 1.0, 2.0], [3.0, NAN, 5.0]], ("x", "y"))
    check(x.weighted(da([1.0, 3.0])).mean("y"), [1.0, 4.0])


def test_weights_with_extra_dim_give_one_mean_per_weight_set():
    w = da([[1.0, 0.0], [1.0, 1.0], [0.0, 3.0]], ("x", "region"))
    result = da([1.0, 2.0, 6.0]).weighted(w).mean("x")
    assert result.dims == ("region",)
    check(result, [1.5, 5.0])


def test_transposed_weights(random_xy):
    v, w = random_xy
    x = da(v, ("x", "y"))
    check(x.weighted(da(w.T, ("y", "x"))).mean(), reference_mean(v, w))


def test_weights_matched_by_label_not_position():
    x = da([1.0, 2.0, 3.0], coords={"x": [10, 20, 30]})
    w = da([5.0, 0.0, 1.0], coords={"x": [30, 20, 10]})
    check(x.weighted(w).mean(), (1 * 1 + 3 * 5) / 6)


def test_partial_overlap_uses_common_labels_in_both_sums():
    x = da([1.0, 2.0, 3.0], coords={"x": [0, 1, 2]})
    w = da([1.0, 3.0, 100.0], coords={"x": [1, 2, 3]})
    check(x.weighted(w).mean(), (2 * 1 + 3 * 3) / 4)


def test_unknown_dim_raises():
    with pytest.raises(ValueError, match="not found"):
        da([1.0, 2.0]).weighted(da([1.0, 1.0])).mean("nope")


def test_remaining_coords_kept_and_inputs_unchanged():
    x = da([[1.0, NAN], [3.0, 4.0]], ("x", "y"), coords={"y": [7, 8]})
    w = da([1.0, 3.0])
    x0, w0 = x.copy(deep=True), w.copy(deep=True)
    result = x.weighted(w).mean("x")
    xr.testing.assert_allclose(result, da([2.5, 4.0], "y", coords={"y": [7, 8]}))
    xr.testing.assert_identical(x, x0)
    xr.testing.assert_identical(w, w0)


# --------------------------------------------------------------------------
# Typical scientific uses
# --------------------------------------------------------------------------


def test_area_weighted_global_mean_against_analytic():
    # The mean of sin(lat)**2 over a sphere is exactly 1/3.
    lat = np.arange(-89.5, 90, 1.0)
    lon = np.arange(0, 360, 10.0)
    field = da(np.sin(np.deg2rad(lat)) ** 2, "lat", coords={"lat": lat})
    field = field.expand_dims(lon=lon).transpose("lat", "lon")
    w = np.cos(np.deg2rad(xr.DataArray(lat, dims="lat", coords={"lat": lat})))
    # Midpoint rule at 1 degree: error is O(1e-4)
    check(field.weighted(w).mean(("lat", "lon")), 1 / 3, rtol=2e-4)
    assert abs(field.mean().item() - 1 / 3) > 0.1  # unweighted is far off


def test_annual_mean_from_monthly_means():
    days = pd.date_range("2001-01-01", "2001-12-31")
    daily = da(np.random.default_rng(1).normal(size=365), "time", coords={"time": days})
    monthly = daily.resample(time="MS").mean()
    result = monthly.weighted(monthly.time.dt.days_in_month).mean("time")
    check(result, daily.values.mean())


@pytest.mark.parametrize("weight_dtype", ["f4", "f8"])
def test_float32_field(weight_dtype):
    rng = np.random.default_rng(3)
    lat = np.linspace(-89, 89, 90)
    v = (280 + 20 * rng.normal(size=(90, 180))).astype("f4")
    w = np.cos(np.deg2rad(lat)).astype(weight_dtype)
    expected = reference_mean(v, np.broadcast_to(w[:, None], v.shape))
    # Single precision summation limits accuracy, hence the loose tolerance.
    check(da(v, ("lat", "lon")).weighted(da(w, "lat")).mean(), expected, rtol=1e-5)


def test_complex_data():
    check(da([1 + 1j, 3 - 1j]).weighted(da([1.0, 3.0])).mean(), 2.5 - 0.5j)


# --------------------------------------------------------------------------
# Integer and boolean inputs
# --------------------------------------------------------------------------

INT_DTYPES = ["i1", "u1", "i2", "u2", "i4", "u4", "i8"]


@pytest.mark.parametrize("dtype", INT_DTYPES)
def test_small_integers_have_fractional_mean(dtype):
    v, w = np.array([1, 2], dtype), np.array([1, 3], dtype)
    check(da(v).weighted(da(w)).mean(), 1.75, rtol=1e-6)


@pytest.mark.parametrize("dtype", INT_DTYPES)
def test_integer_data_float_weights(dtype):
    v, w = np.full(1000, 100, dtype), np.full(1000, 0.5)
    check(da(v).weighted(da(w)).mean(), 100.0)


@pytest.mark.parametrize("dtype", ["i1", "u1"])
def test_month_lengths_in_8bit_weights(dtype):
    # The weights sum to 365, which does not fit in 8 bits.
    days = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31], dtype)
    v = np.arange(12.0)
    check(da(v).weighted(da(days)).mean(), reference_mean(v, days))


@pytest.mark.parametrize("dtype", ["i2", "u2"])
def test_16bit_count_weights(dtype):
    # e.g. number of observations per bin; the total is 100_000
    v, counts = np.array([1.0, 2.0, 3.0, 4.0]), np.full(4, 25_000, dtype)
    check(da(v).weighted(da(counts)).mean(), 2.5)


def test_int32_population_weights():
    # Total population 4.5e9 exceeds the int32 range.
    v = np.array([10.0, 20.0, 30.0])
    population = np.full(3, 1_500_000_000, "i4")
    check(da(v).weighted(da(population)).mean(), 20.0)


@pytest.mark.parametrize("dtype", ["u1", "i2"])
def test_packed_integer_data_with_integer_weights(dtype):
    # e.g. an image or packed raster averaged with weights of the same dtype
    v = np.array([100, 200, 250, 150] * 100, dtype)
    w = np.array([1, 2, 2, 1] * 100, dtype)
    check(da(v).weighted(da(w)).mean(), reference_mean(v, w), rtol=1e-6)


def test_uint8_data_with_boolean_mask_weights():
    # Mean of the selected pixels of an 8 bit image
    v = np.array([200, 100, 220, 240], "u1")
    mask = np.array([True, False, True, True])
    check(da(v).weighted(da(mask)).mean(), 220.0)


def test_boolean_weights_on_float_data():
    check(da([1.0, 2.0, 6.0]).weighted(da([True, True, False])).mean(), 1.5)


@pytest.mark.parametrize("weight_dtype", [int, float])
def test_boolean_data_gives_weighted_fraction(weight_dtype):
    w = np.array([1, 2, 3, 4], weight_dtype)
    check(da([True, True, False, False]).weighted(da(w)).mean(), 0.3)


def test_boolean_data_with_boolean_weights():
    # Fraction of True inside the mask: 2 of 3
    x, mask = da([True, True, False, True]), da([True, True, True, False])
    check(x.weighted(mask).mean(), 2 / 3)


# --------------------------------------------------------------------------
# Dask
# --------------------------------------------------------------------------


@pytest.mark.parametrize("chunk_weights", [False, True])
@pytest.mark.parametrize("dim", ["x", "y", None])
def test_dask_matches_numpy(random_xy, chunk_weights, dim):
    pytest.importorskip("dask")
    v, _ = random_xy
    v = v.copy()
    v[0, 0] = v[3, 2] = NAN
    x, w = da(v, ("x", "y")), da(np.arange(1.0, 7.0))
    lazy_w = w.chunk(x=4) if chunk_weights else w
    result = x.chunk(x=2, y=3).weighted(lazy_w).mean(dim)
    assert result.chunks is not None
    check(result.compute(), x.weighted(w).mean(dim).values)


def test_dask_nan_weights_raise_on_compute():
    pytest.importorskip("dask")
    lazy = da([1.0, 2.0]).weighted(da([1.0, NAN]).chunk()).mean()
    with pytest.raises(ValueError, match="cannot contain missing values"):
        lazy.compute()
