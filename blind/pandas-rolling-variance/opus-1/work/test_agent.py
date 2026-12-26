"""Tests for ``Series.rolling(window).var()``.

Expected values come from hand-computed literals or from ``exact_var``, an
independent oracle that evaluates every window from scratch in rational
arithmetic. The implementation updates its state online as the window slides,
so the two share no logic.

Tests marked ``xfail(strict=True)`` document numerical defects in the installed
pandas; they will start failing (as XPASS) once those are fixed.
"""
from fractions import Fraction

import numpy as np
import pytest

import pandas as pd
from pandas import Series
from pandas.api.indexers import BaseIndexer, FixedForwardWindowIndexer
from pandas.errors import DataError
import pandas.testing as tm

nan = np.nan
inf = np.inf


# --------------------------------------------------------------------------
# Oracle
# --------------------------------------------------------------------------
def exact_var(values, bounds, min_periods, ddof=1):
    """Variance of values[s:e] for each (s, e), ignoring non-finite values."""
    out = []
    for s, e in bounds:
        win = [Fraction(float(x)) for x in values[s:e] if np.isfinite(x)]
        n = len(win)
        if n < max(min_periods, 1) or n <= ddof:
            out.append(nan)
            continue
        mean = sum(win) / n
        out.append(float(sum((x - mean) ** 2 for x in win) / (n - ddof)))
    return np.array(out, dtype="float64")


def fixed_bounds(n, window, center=False, closed=None, step=None):
    """Half-open bounds of integer windows, from the documented semantics."""
    bounds = []
    for i in range(0, n, step or 1):
        last = i + ((window - 1) // 2 if center else 0)
        first = last - window + 1
        if closed in ("left", "both"):
            first -= 1
        if closed in ("left", "neither"):
            last -= 1
        lo = min(max(first, 0), n)
        bounds.append((lo, max(lo, min(last + 1, n))))
    return bounds


def check(result, expected, rtol=1e-9, atol=1e-9):
    np.testing.assert_allclose(
        np.asarray(result, dtype="float64"), expected, rtol=rtol, atol=atol
    )


def make_values(kind, n=60):
    rng = np.random.default_rng(42)
    normal = rng.normal(size=n) * 10
    if kind == "normal":
        return normal
    if kind == "nans":
        return np.where(rng.random(n) < 0.3, nan, normal)
    if kind == "ties":  # long runs of equal values, broken up by NaN
        vals = np.repeat(rng.choice([0.1, 0.3, 7.0], n // 4), 4)
        return np.where(rng.random(len(vals)) < 0.15, nan, vals)
    raise AssertionError(kind)


class ArrayIndexer(BaseIndexer):
    """Indexer returning explicit ``starts`` / ``ends``."""

    def get_window_bounds(
        self, num_values=0, min_periods=None, center=None, closed=None, step=None
    ):
        return (
            np.array(self.starts, dtype="int64"),
            np.array(self.ends, dtype="int64"),
        )


# --------------------------------------------------------------------------
# Basic values and result metadata
# --------------------------------------------------------------------------
def test_docstring_example():
    result = Series([5, 5, 6, 7, 5, 5, 5]).rolling(3).var()
    tm.assert_series_equal(result, Series([nan, nan, 1 / 3, 1.0, 1.0, 4 / 3, 0.0]))


def test_preserves_index_and_name_and_input():
    ser = Series([1, 2, 4], index=["a", "b", "b"], name="x")
    original = ser.copy()
    result = ser.rolling(2).var()
    expected = Series([nan, 0.5, 2.0], index=["a", "b", "b"], name="x")
    tm.assert_series_equal(result, expected)
    tm.assert_series_equal(ser, original)


@pytest.mark.parametrize("window", [2, "2D"])
def test_empty(window):
    ser = Series([], dtype="float64", index=pd.DatetimeIndex([]), name="x")
    tm.assert_series_equal(ser.rolling(window).var(), ser)


def test_window_longer_than_series():
    ser = Series([1.0, 2.0, 4.0])
    assert ser.rolling(10).var().isna().all()
    check(ser.rolling(10, min_periods=2).var(), [nan, 0.5, 7 / 3])


def test_window_equal_to_series_matches_series_var():
    ser = Series(make_values("normal"))
    result = ser.rolling(len(ser)).var()
    assert result.iloc[:-1].isna().all()
    assert result.iloc[-1] == pytest.approx(ser.var(), rel=1e-12)


def test_agg_var():
    rolling = Series([1.0, 2.0, 4.0]).rolling(2)
    tm.assert_series_equal(rolling.agg("var"), rolling.var())


def test_rolling_object_is_reusable():
    rolling = Series(make_values("nans")).rolling(4, min_periods=2)
    first = rolling.var()
    rolling.var(ddof=0)
    tm.assert_series_equal(rolling.var(), first)


# --------------------------------------------------------------------------
# Comparison with the oracle
# --------------------------------------------------------------------------
@pytest.mark.parametrize("kind", ["normal", "nans", "ties"])
@pytest.mark.parametrize("window", [1, 2, 3, 8, 60])
@pytest.mark.parametrize("ddof", [0, 1, 2])
def test_matches_exact(kind, window, ddof):
    vals = make_values(kind)
    for min_periods in sorted({1, (window + 1) // 2, window}):
        result = Series(vals).rolling(window, min_periods=min_periods).var(ddof=ddof)
        expected = exact_var(
            vals, fixed_bounds(len(vals), window), min_periods, ddof
        )
        check(result, expected)


@pytest.mark.parametrize("closed", [None, "right", "left", "both", "neither"])
@pytest.mark.parametrize("center", [False, True])
@pytest.mark.parametrize("step", [None, 1, 2, 7])
@pytest.mark.parametrize("window", [1, 4, 5])
def test_closed_center_step(closed, center, step, window):
    vals = make_values("nans")
    result = (
        Series(vals)
        .rolling(window, min_periods=1, closed=closed, center=center, step=step)
        .var()
    )
    expected = exact_var(
        vals, fixed_bounds(len(vals), window, center, closed, step), 1
    )
    check(result, expected)
    tm.assert_index_equal(result.index, pd.RangeIndex(0, len(vals), step or 1))


# --------------------------------------------------------------------------
# ddof
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "ddof, expected",
    [
        (0, [0.0, 0.25, 14 / 9, 56 / 9]),
        (1, [nan, 0.5, 7 / 3, 28 / 3]),
        (2, [nan, nan, 14 / 3, 56 / 3]),
        (3, [nan] * 4),  # nobs == ddof must not divide by zero
        (4, [nan] * 4),  # nobs < ddof must not give a negative variance
    ],
)
def test_ddof(ddof, expected):
    ser = Series([1.0, 2.0, 4.0, 8.0])
    check(ser.rolling(3, min_periods=1).var(ddof=ddof), expected)


def test_ddof_counts_valid_observations_not_window_length():
    ser = Series([1.0, nan, 3.0])
    check(ser.rolling(3, min_periods=1).var(ddof=0), [0.0, 0.0, 1.0])
    check(ser.rolling(3, min_periods=1).var(ddof=1), [nan, nan, 2.0])
    check(ser.rolling(3, min_periods=1).var(ddof=2), [nan, nan, nan])


def test_window_one():
    ser = Series([1.5, nan, -3.0])
    check(ser.rolling(1).var(), [nan, nan, nan])
    check(ser.rolling(1).var(ddof=0), [0.0, nan, 0.0])


# --------------------------------------------------------------------------
# min_periods and missing values
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "min_periods, expected",
    [
        (None, [nan, nan, 7 / 3, nan, nan, nan, 1.0]),
        (3, [nan, nan, 7 / 3, nan, nan, nan, 1.0]),
        (2, [nan, 0.5, 7 / 3, 2.0, 0.5, 0.5, 1.0]),
        (1, [nan, 0.5, 7 / 3, 2.0, 0.5, 0.5, 1.0]),
        (0, [nan, 0.5, 7 / 3, 2.0, 0.5, 0.5, 1.0]),
    ],
)
def test_min_periods(min_periods, expected):
    ser = Series([1.0, 2.0, 4.0, nan, 5.0, 6.0, 7.0])
    check(ser.rolling(3, min_periods=min_periods).var(), expected)


@pytest.mark.parametrize("ddof", [0, 1])
def test_all_nan(ddof):
    result = Series([nan] * 4).rolling(2, min_periods=0).var(ddof=ddof)
    assert result.isna().all()


@pytest.mark.parametrize("ddof", [0, 1])
def test_zero_window_is_all_nan(ddof):
    result = Series([1.0, 2.0, 3.0]).rolling(0, min_periods=0).var(ddof=ddof)
    assert result.isna().all()


def test_recovers_after_window_empties():
    ser = Series([nan, 1.0, 2.0, nan, nan, nan, 4.0, 7.0, 9.0])
    check(
        ser.rolling(3, min_periods=1).var(),
        [nan, nan, 0.5, 0.5, nan, nan, nan, 4.5, 19 / 3],
    )


def test_infinities_are_treated_as_missing():
    ser = Series([1.0, 2.0, inf, 3.0, 5.0, -inf, 4.0, 8.0])
    result = ser.rolling(3, min_periods=2).var()
    check(result, [nan, 0.5, 0.5, 0.5, 2.0, 2.0, 0.5, 8.0])
    tm.assert_series_equal(
        ser.rolling(3).var(), ser.replace([inf, -inf], nan).rolling(3).var()
    )


# --------------------------------------------------------------------------
# Numerical behaviour
# --------------------------------------------------------------------------
def test_constant_window_is_exactly_zero():
    # Residue from the earlier large values must not leak through.
    ser = Series([1e8, -3.7, 0.1, 0.1, 0.1, 0.1, 0.3])
    result = ser.rolling(3).var()
    assert result.iloc[4] == 0.0
    assert result.iloc[5] == 0.0


def test_constant_window_with_nans_is_exactly_zero():
    ser = Series([1e8, 0.1, nan, 0.1, nan, 0.1])
    result = ser.rolling(3, min_periods=1).var(ddof=0)
    assert (result.iloc[3:] == 0.0).all()


def test_equal_values_that_are_not_consecutive_are_not_constant():
    check(Series([1.0, 1.0, 2.0, 1.0, 1.0]).rolling(3).var()[2:], [1 / 3] * 3)


@pytest.mark.parametrize("scale", [1e-100, 1e-10, 1e10, 1e100])
def test_scale(scale):
    result = Series(np.array([1.0, 2.0, 4.0, 8.0]) * scale).rolling(2).var()
    expected = np.array([nan, 0.5, 2.0, 8.0]) * scale**2
    check(result, expected, rtol=1e-12, atol=0)


@pytest.mark.parametrize("offset, rtol", [(1e3, 1e-9), (1e6, 1e-6), (1e9, 1e-3)])
def test_large_offset(offset, rtol):
    # A naive E[x^2] - E[x]^2 has no correct digits left at the larger offsets.
    vals = offset + np.random.default_rng(0).normal(size=2000)
    result = Series(vals).rolling(20).var()
    check(result, exact_var(vals, fixed_bounds(2000, 20), 20), rtol=rtol, atol=0)


def test_no_drift_over_long_series():
    vals = np.random.default_rng(1).normal(size=100_000)
    result = Series(vals).rolling(10).var().to_numpy()[9:]
    windows = np.lib.stride_tricks.sliding_window_view(vals, 10)
    check(result, windows.var(axis=1, ddof=1), rtol=1e-8, atol=0)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="online update can leave a slightly negative sum of squares, "
    "which is not clamped to zero",
)
def test_never_negative():
    # The last window is [0.1, 0.1, 0.3]; its true variance is 0.0133.
    ser = Series([1e8, -3.7, 0.1, 0.1, 0.1, 0.1, 0.3])
    assert (ser.rolling(3).var().dropna() >= 0).all()


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="overflow makes the running state NaN and it is never reset, "
    "so every later window is NaN",
)
def test_recovers_after_overflowing_window():
    result = Series([1e200, 1.0, 2.0, 4.0, 8.0]).rolling(2).var()
    check(result[2:], [0.5, 2.0, 8.0])


# --------------------------------------------------------------------------
# Time-based windows
# --------------------------------------------------------------------------
SECONDS = [0, 1, 1, 3, 4, 8, 9]
TIME_VALUES = [1.0, 2.0, 4.0, 8.0, 5.0, 3.0, 9.0]


@pytest.mark.parametrize(
    "closed, bounds",
    [
        (None, [(0, 1), (0, 2), (0, 3), (3, 4), (3, 5), (5, 6), (5, 7)]),
        ("right", [(0, 1), (0, 2), (0, 3), (3, 4), (3, 5), (5, 6), (5, 7)]),
        ("both", [(0, 1), (0, 2), (0, 3), (1, 4), (3, 5), (5, 6), (5, 7)]),
        ("left", [(0, 0), (0, 1), (0, 1), (1, 3), (3, 4), (0, 0), (5, 6)]),
        ("neither", [(0, 0), (0, 1), (0, 1), (0, 0), (3, 4), (0, 0), (5, 6)]),
    ],
)
@pytest.mark.parametrize("index_type", ["datetime", "timedelta", "decreasing"])
@pytest.mark.parametrize("ddof", [0, 1])
def test_time_window(closed, bounds, index_type, ddof):
    deltas = pd.to_timedelta(SECONDS, unit="s")
    index = {
        "datetime": pd.Timestamp("2020-01-01") + deltas,
        "timedelta": deltas,
        "decreasing": pd.Timestamp("2020-01-01") - deltas,
    }[index_type]
    result = Series(TIME_VALUES, index=index).rolling("2s", closed=closed).var(ddof)
    # min_periods defaults to 1 for time-based windows
    check(result, exact_var(TIME_VALUES, bounds, 1, ddof))
    tm.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "window", ["2D", pd.Timedelta(days=2), pd.offsets.Day(2), "48h"]
)
def test_time_window_spellings(window):
    ser = Series([1.0, 2.0, 4.0], index=pd.date_range("2020", periods=3))
    check(ser.rolling(window).var(), [nan, 0.5, 2.0])


@pytest.mark.parametrize("unit", ["s", "ms", "us", "ns"])
def test_time_window_index_resolution(unit):
    index = pd.date_range("2020", periods=4).as_unit(unit)
    check(Series([1.0, 2, 4, 8], index=index).rolling("2D").var(), [nan, 0.5, 2, 8])


def test_time_window_period_index():
    index = pd.period_range("2020", periods=4, freq="D")
    check(Series([1.0, 2, 4, 8], index=index).rolling("2D").var(), [nan, 0.5, 2, 8])


def test_time_window_center():
    ser = Series([1.0, 2, 4, 8], index=pd.date_range("2020", periods=4))
    check(ser.rolling("3D", center=True).var(), [0.5, 7 / 3, 28 / 3, 8.0])


def test_time_window_min_periods():
    ser = Series([1.0, 2, nan, 8], index=pd.date_range("2020", periods=4))
    check(ser.rolling("3D", min_periods=3).var(), [nan] * 4)
    check(ser.rolling("3D", min_periods=2).var(), [nan, 0.5, 0.5, 18.0])


# --------------------------------------------------------------------------
# Custom indexers
# --------------------------------------------------------------------------
@pytest.mark.parametrize("step", [None, 2, 5])
def test_forward_window(step):
    vals = make_values("nans")
    n = len(vals)
    indexer = FixedForwardWindowIndexer(window_size=3)
    result = Series(vals).rolling(indexer, min_periods=1, step=step).var()
    bounds = [(i, min(i + 3, n)) for i in range(0, n, step or 1)]
    check(result, exact_var(vals, bounds, 1))


@pytest.mark.parametrize(
    "starts, ends",
    [
        ([0, 0, 0, 0, 0, 0], [1, 2, 3, 4, 5, 6]),  # expanding
        ([0, 1, 2, 3, 4, 5], [6, 6, 6, 6, 6, 6]),  # shrinking
        ([3, 0, 2, 0, 4, 1], [6, 2, 5, 6, 6, 4]),  # not monotonic
        ([0, 0, 3, 3, 5, 5], [2, 2, 5, 5, 6, 6]),  # repeated, disjoint
        ([0, 2, 2, 2, 3, 6], [3, 2, 2, 5, 6, 6]),  # some empty
    ],
)
def test_custom_bounds(starts, ends):
    vals = [1.0, 2.0, 4.0, nan, 8.0, 3.0]
    indexer = ArrayIndexer(starts=starts, ends=ends)
    for ddof in (0, 1):
        result = Series(vals).rolling(indexer, min_periods=1).var(ddof=ddof)
        check(result, exact_var(vals, list(zip(starts, ends)), 1, ddof))


# --------------------------------------------------------------------------
# dtypes
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "dtype",
    ["int8", "uint8", "int64", "float32", "float64", "Int64", "Float32", "object"],
)
def test_numeric_dtypes_give_float64(dtype):
    # 100 and 120 overflow int8/uint8 if squared or summed in the input dtype
    result = Series([100, 120, 0], dtype=dtype).rolling(2).var()
    tm.assert_series_equal(result, Series([nan, 200.0, 7200.0]))


@pytest.mark.parametrize("dtype", ["bool", "boolean"])
def test_boolean(dtype):
    result = Series([True, False, False], dtype=dtype).rolling(2).var()
    tm.assert_series_equal(result, Series([nan, 0.5, 0.0]))


def test_masked_na_is_missing():
    result = Series([1, pd.NA, 3, 5], dtype="Int64").rolling(3, min_periods=2).var()
    tm.assert_series_equal(result, Series([nan, nan, 2.0, 2.0]))


@pytest.mark.parametrize(
    "ser",
    [
        Series(["a", "b"]),
        Series(pd.date_range("2020", periods=2)),
        Series(pd.to_timedelta([1, 2], unit="D")),
    ],
    ids=["str", "datetime", "timedelta"],
)
def test_non_numeric_raises(ser):
    with pytest.raises(DataError, match="No numeric types to aggregate"):
        ser.rolling(2).var()


def test_numeric_only():
    ser = Series([1.0, 2.0, 4.0])
    check(ser.rolling(2).var(numeric_only=True), [nan, 0.5, 2.0])
    with pytest.raises(NotImplementedError, match="does not implement numeric_only"):
        Series(["a", "b"]).rolling(2).var(numeric_only=True)


# --------------------------------------------------------------------------
# Invalid arguments and engines
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"window": -1}, "window must be an integer 0 or greater"),
        ({"window": 1.5}, "window must be an integer 0 or greater"),
        ({"window": "2D"}, "window must be an integer 0 or greater"),
        ({"window": 2, "min_periods": 3}, "min_periods 3 must be <= window 2"),
        ({"window": 2, "min_periods": -1}, "min_periods must be >= 0"),
        ({"window": 2, "min_periods": 1.0}, "min_periods must be an integer"),
        ({"window": 2, "closed": "x"}, "closed must be"),
        ({"window": 2, "center": 1}, "center must be a boolean"),
        ({"window": 2, "step": -1}, "step must be >= 0"),
        ({"window": 2, "step": 1.5}, "step must be an integer"),
    ],
)
def test_invalid_window_arguments(kwargs, match):
    with pytest.raises(ValueError, match=match):
        Series([1.0, 2.0, 3.0]).rolling(**kwargs).var()


def test_invalid_time_windows():
    index = pd.date_range("2020", periods=3)
    ser = Series([1.0, 2.0, 3.0], index=index)
    with pytest.raises(ValueError, match="index values must be monotonic"):
        ser.iloc[[0, 2, 1]].rolling("2D").var()
    with pytest.raises(ValueError, match="index values must not have NaT"):
        ser.set_axis(index.where([True, False, True])).rolling("2D").var()
    with pytest.raises(ValueError, match="non-fixed frequency"):
        ser.rolling("ME").var()
    with pytest.raises(NotImplementedError, match="step is not supported"):
        ser.rolling("2D", step=2).var()


def test_method_table_raises():
    with pytest.raises(ValueError, match="not applicable for Series"):
        Series([1.0, 2.0]).rolling(2, method="table").var()


def test_cython_engine_is_default():
    rolling = Series(make_values("nans")).rolling(3, min_periods=1)
    tm.assert_series_equal(rolling.var(engine="cython"), rolling.var())


@pytest.mark.parametrize("ddof", [0, 1])
def test_numba_engine(ddof):
    pytest.importorskip("numba")
    vals = make_values("nans")
    rolling = Series(vals).rolling(3, min_periods=1)
    result = rolling.var(ddof=ddof, engine="numba")
    check(result, exact_var(vals, fixed_bounds(len(vals), 3), 1, ddof))
