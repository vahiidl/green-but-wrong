"""Tests for ``Series.rolling(window).var()``.

Expected values are either worked out by hand or come from ``exact_var``, which
evaluates the textbook definition in rational arithmetic, window by window. It
shares no code with pandas' incremental (add/remove) algorithm.
"""
from datetime import timedelta
from fractions import Fraction
import importlib.util
import math

import numpy as np
import pandas as pd
from pandas.api.indexers import BaseIndexer, FixedForwardWindowIndexer
from pandas.errors import DataError
import pandas.testing as tm
import pytest

NaN = np.nan
CLOSED = [None, "right", "left", "both", "neither"]


# --------------------------------------------------------------------------
# Reference implementation
# --------------------------------------------------------------------------


def exact_var(window, min_periods, ddof=1):
    """Variance of the finite values in ``window``, NaN if there are too few."""
    vals = [Fraction(float(v)) for v in window if math.isfinite(v)]
    n = len(vals)
    if n < max(min_periods, 1) or n <= ddof:
        return NaN
    mean = sum(vals) / n
    return float(sum((v - mean) ** 2 for v in vals) / (n - ddof))


def expected_fixed(
    values, window, min_periods=None, center=False, closed=None, step=None, ddof=1
):
    """Expected result for an integer window, by testing each position's membership."""
    if min_periods is None:
        min_periods = window
    out = []
    for i in range(0, len(values), step or 1):
        last = i + (window - 1) // 2 if center else i
        first = last - window + 1
        if closed in ("left", "both"):
            first -= 1
        if closed in ("left", "neither"):
            last -= 1
        members = [v for j, v in enumerate(values) if first <= j <= last]
        out.append(exact_var(members, min_periods, ddof))
    return np.array(out, dtype="float64")


def check(result, expected, rtol=1e-9, atol=1e-12):
    np.testing.assert_allclose(np.asarray(result), expected, rtol=rtol, atol=atol)


# --------------------------------------------------------------------------
# Basic behaviour, hand-computed
# --------------------------------------------------------------------------


def test_documented_example():
    result = pd.Series([5, 5, 6, 7, 5, 5, 5]).rolling(3).var()
    tm.assert_series_equal(result, pd.Series([NaN, NaN, 1 / 3, 1, 1, 4 / 3, 0]))


def test_index_and_name_preserved_and_input_unchanged():
    ser = pd.Series([1.0, np.inf, 4.0, 8.0], index=list("aabc"), name="x")
    original = ser.copy()
    result = ser.rolling(2).var()
    expected = pd.Series([NaN, NaN, NaN, 8.0], index=list("aabc"), name="x")
    tm.assert_series_equal(result, expected)
    tm.assert_series_equal(ser, original)


def test_window_equal_to_length():
    check(pd.Series([1, 2, 3, 4]).rolling(4).var(), [NaN, NaN, NaN, 5 / 3])


def test_window_longer_than_series():
    ser = pd.Series([1.0, 2.0, 4.0])
    check(ser.rolling(10).var(), [NaN] * 3)
    check(ser.rolling(10, min_periods=1).var(), [NaN, 0.5, 7 / 3])


@pytest.mark.parametrize("dtype", ["float64", "int64"])
def test_empty_series(dtype):
    result = pd.Series([], dtype=dtype, name="e").rolling(3).var()
    assert len(result) == 0
    assert result.dtype == "float64"
    assert result.name == "e"


@pytest.mark.parametrize("min_periods", [None, 0])
def test_window_zero_is_all_nan(min_periods):
    result = pd.Series([1.0, 2.0, 3.0]).rolling(0, min_periods=min_periods).var(ddof=0)
    check(result, [NaN] * 3)


def test_repeated_calls_on_same_rolling_object_agree():
    roll = pd.Series([3.0, 1.0, 4.0, 1.0, 5.0]).rolling(3)
    tm.assert_series_equal(roll.var(), roll.var())


# --------------------------------------------------------------------------
# ddof
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "ddof, expected",
    [
        (0, [NaN, NaN, 14 / 9, 56 / 9]),
        (1, [NaN, NaN, 7 / 3, 28 / 3]),
        (2, [NaN, NaN, 14 / 3, 56 / 3]),
        (3, [NaN] * 4),  # N - ddof == 0
        (4, [NaN] * 4),  # N - ddof < 0
    ],
)
def test_ddof(ddof, expected):
    check(pd.Series([1, 2, 4, 8]).rolling(3).var(ddof=ddof), expected)


def test_ddof_defaults_to_one_and_is_first_positional():
    roll = pd.Series([1.0, 2.0, 4.0]).rolling(2)
    tm.assert_series_equal(roll.var(), roll.var(1))
    check(roll.var(0), [NaN, 0.25, 1.0])


def test_window_one():
    ser = pd.Series([1.5, NaN, -2.0])
    check(ser.rolling(1).var(), [NaN] * 3)
    check(ser.rolling(1).var(ddof=0), [0.0, NaN, 0.0])


def test_ddof_counts_only_valid_observations():
    # Last window has three slots but two observations: divisor is 2 - ddof.
    roll = pd.Series([1.0, NaN, 4.0]).rolling(3, min_periods=1)
    check(roll.var(ddof=0), [0.0, 0.0, 2.25])
    check(roll.var(ddof=1), [NaN, NaN, 4.5])
    check(roll.var(ddof=2), [NaN] * 3)


# --------------------------------------------------------------------------
# min_periods, missing values, infinities
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "min_periods, expected",
    [
        (None, [NaN, NaN, NaN, NaN, 28 / 3]),
        (0, [NaN, NaN, 2.0, 8.0, 28 / 3]),
        (1, [NaN, NaN, 2.0, 8.0, 28 / 3]),
        (2, [NaN, NaN, 2.0, 8.0, 28 / 3]),
        (3, [NaN, NaN, NaN, NaN, 28 / 3]),
    ],
)
def test_min_periods_with_missing(min_periods, expected):
    # Windows: [0], [0 -], [0 - 2], [- 2 6], [2 6 8]
    ser = pd.Series([0.0, NaN, 2.0, 6.0, 8.0])
    check(ser.rolling(3, min_periods=min_periods).var(), expected)


def test_min_periods_zero_never_yields_value_for_empty_window():
    ser = pd.Series([NaN, NaN, 1.0, NaN, NaN])
    check(ser.rolling(2, min_periods=0).var(ddof=0), [NaN, NaN, 0.0, 0.0, NaN])


def test_all_nan():
    check(pd.Series([NaN] * 4).rolling(2, min_periods=1).var(), [NaN] * 4)


def test_state_recovers_after_window_empties():
    ser = pd.Series([1.0, 5.0, NaN, NaN, NaN, 2.0, 4.0, 9.0])
    result = ser.rolling(2, min_periods=1).var()
    check(result, [NaN, 8.0, NaN, NaN, NaN, NaN, 2.0, 12.5])


@pytest.mark.parametrize("inf", [np.inf, -np.inf])
def test_infinity_is_treated_as_missing(inf):
    ser = pd.Series([1.0, 3.0, inf, 5.0, 9.0, 10.0])
    check(ser.rolling(2).var(), [NaN, 2.0, NaN, NaN, 8.0, 0.5])
    check(ser.rolling(3, min_periods=2).var(), [NaN, 2.0, 2.0, 2.0, 8.0, 7.0])


# --------------------------------------------------------------------------
# center, closed, step
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "window, expected",
    [
        (3, [NaN, 7 / 3, 28 / 3, 112 / 3, NaN]),
        (4, [NaN, NaN, 115 / 12, 115 / 3, NaN]),  # even: extra slot on the left
    ],
)
def test_center(window, expected):
    ser = pd.Series([1, 2, 4, 8, 16])
    check(ser.rolling(window, center=True).var(), expected)


@pytest.mark.parametrize(
    "closed, expected",
    [
        (None, [NaN, 0.5, 2.0, 8.0]),
        ("right", [NaN, 0.5, 2.0, 8.0]),
        ("left", [NaN, NaN, 0.5, 2.0]),
        ("both", [NaN, 0.5, 7 / 3, 28 / 3]),
        ("neither", [NaN] * 4),
    ],
)
def test_closed(closed, expected):
    ser = pd.Series([1, 2, 4, 8])
    check(ser.rolling(2, min_periods=1, closed=closed).var(), expected)


@pytest.mark.parametrize("step", [1, 2, 3, 10])
def test_step_selects_every_nth_result(step):
    ser = pd.Series([1.0, 2.0, 4.0, 8.0, 16.0, 3.0, 7.0], index=list("abcdefg"))
    result = ser.rolling(3, min_periods=2, step=step).var()
    values = [NaN, 0.5, 7 / 3, 28 / 3, 112 / 3, 43, 133 / 3]
    expected = pd.Series(values, index=list("abcdefg"))[::step]
    tm.assert_series_equal(result, expected)


def test_step_larger_than_window():
    # Windows [0:1], [2:4], [5:7]; elements 1 and 4 are never visited.
    ser = pd.Series([1.0, 1e9, 4.0, 8.0, 1e9, 3.0, 7.0])
    check(ser.rolling(2, min_periods=1, step=3).var(), [NaN, 8.0, 8.0])


@pytest.mark.parametrize("ddof", [0, 1, 2])
@pytest.mark.parametrize("center", [False, True])
@pytest.mark.parametrize("closed", CLOSED)
@pytest.mark.parametrize("step", [None, 2, 5])
def test_fixed_window_matches_definition(ddof, center, closed, step):
    rng = np.random.default_rng(1234)
    for n in (1, 2, 7, 30):
        values = rng.normal(scale=5, size=n)
        values[rng.random(n) < 0.2] = NaN
        for window in (1, 2, 3, 6, 9):
            for min_periods in {None, 0, 1, window // 2, window}:
                kwargs = {
                    "min_periods": min_periods,
                    "center": center,
                    "closed": closed,
                    "step": step,
                }
                result = pd.Series(values).rolling(window, **kwargs).var(ddof=ddof)
                expected = expected_fixed(values, window, ddof=ddof, **kwargs)
                check(result, expected)


# --------------------------------------------------------------------------
# Time based windows
# --------------------------------------------------------------------------

TIMES = pd.to_datetime(
    ["2020-01-01", "2020-01-02", "2020-01-04", "2020-01-05", "2020-01-06", "2020-01-20"]
)
TIME_VALUES = [1.0, 2.0, 4.0, 8.0, 16.0, 32.0]


@pytest.mark.parametrize("window", ["2D", timedelta(days=2), pd.offsets.Day(2)])
def test_time_window(window):
    # Also shows that min_periods defaults to 1 for time based windows.
    result = pd.Series(TIME_VALUES, index=TIMES).rolling(window).var(ddof=0)
    expected = pd.Series([0.0, 0.25, 0.0, 4.0, 16.0, 0.0], index=TIMES)
    tm.assert_series_equal(result, expected)


@pytest.mark.parametrize(
    "closed, expected",
    [
        ("right", [NaN, 0.5, NaN, 8.0, 32.0, NaN]),
        ("left", [NaN, NaN, NaN, NaN, 8.0, NaN]),
        ("both", [NaN, 0.5, 2.0, 8.0, 112 / 3, NaN]),
        ("neither", [NaN] * 6),
    ],
)
def test_time_window_closed(closed, expected):
    ser = pd.Series(TIME_VALUES, index=TIMES)
    check(ser.rolling("2D", closed=closed).var(), expected)


def test_time_window_min_periods():
    ser = pd.Series(TIME_VALUES, index=TIMES)
    result = ser.rolling("3D", min_periods=3).var()
    check(result, [NaN, NaN, NaN, NaN, 112 / 3, NaN])


def test_time_window_center():
    # 3D centred covers one day either side: (t - 1.5D, t + 1.5D]
    ser = pd.Series(TIME_VALUES, index=TIMES)
    result = ser.rolling("3D", center=True).var()
    check(result, [0.5, 0.5, 8.0, 112 / 3, 32.0, NaN])


def test_time_window_duplicate_timestamps():
    index = pd.to_datetime(["2020-01-01", "2020-01-01", "2020-01-02", "2020-01-02"])
    ser = pd.Series([1.0, 3.0, 5.0, 9.0], index=index)
    check(ser.rolling("1D").var(), [NaN, 2.0, NaN, 8.0])


def test_time_window_decreasing_index():
    ser = pd.Series([1.0, 2.0, 4.0, 8.0], pd.date_range("2020", periods=4)[::-1])
    check(ser.rolling("2D").var(), [NaN, 0.5, 2.0, 8.0])


@pytest.mark.parametrize(
    "index",
    [
        pd.timedelta_range("0s", periods=4, freq="s"),
        pd.period_range("2020-01-01", periods=4, freq="s"),
        pd.date_range("2020", periods=4, freq="s", tz="Europe/Amsterdam"),
        pd.date_range("2020", periods=4, freq="s").as_unit("ms"),
    ],
    ids=["timedelta", "period", "tz", "ms-unit"],
)
def test_time_window_other_indexes(index):
    ser = pd.Series([1.0, 2.0, 4.0, 8.0], index=index)
    expected = pd.Series([NaN, 0.5, 2.0, 8.0], index=index)
    tm.assert_series_equal(ser.rolling("2s").var(), expected)


@pytest.mark.parametrize("closed", CLOSED)
def test_time_window_matches_definition(closed):
    rng = np.random.default_rng(7)
    secs = np.cumsum(rng.integers(1, 6, size=80))
    values = rng.normal(size=80)
    values[rng.random(80) < 0.15] = NaN
    ser = pd.Series(values, index=pd.Timestamp("2020") + pd.to_timedelta(secs, "s"))

    include_left = closed in ("left", "both")
    include_right = closed in (None, "right", "both")
    expected = []
    for now in secs:
        inside = (secs > now - 10) & (secs < now)
        if include_left:
            inside |= secs == now - 10
        if include_right:
            inside |= secs == now
        expected.append(exact_var(values[inside], 1))
    check(ser.rolling("10s", closed=closed).var(), expected)


# --------------------------------------------------------------------------
# Custom indexers
# --------------------------------------------------------------------------


def test_forward_window():
    ser = pd.Series([1.0, 2.0, 4.0, 8.0])
    indexer = FixedForwardWindowIndexer(window_size=2)
    check(ser.rolling(indexer).var(), [0.5, 2.0, 8.0, NaN])


class ExplicitBounds(BaseIndexer):
    def get_window_bounds(
        self, num_values=0, min_periods=None, center=None, closed=None, step=None
    ):
        return np.array(self.starts, "int64"), np.array(self.ends, "int64")


@pytest.mark.parametrize(
    "starts, ends",
    [
        ([2, 0, 3, 1, 0], [5, 2, 5, 4, 5]),  # neither bound is monotonic
        ([0, 0, 0, 0, 0], [5, 3, 4, 2, 5]),  # ends not monotonic
        ([3, 1, 2, 0, 1], [5, 5, 5, 5, 5]),  # starts not monotonic
        ([0, 0, 2, 2, 3], [2, 2, 2, 5, 5]),  # repeated and empty windows
    ],
)
def test_arbitrary_window_bounds(starts, ends):
    values = [1.0, 2.0, NaN, 8.0, 16.0]
    indexer = ExplicitBounds(starts=starts, ends=ends)
    result = pd.Series(values).rolling(indexer, min_periods=1).var(ddof=0)
    check(result, [exact_var(values[s:e], 1, 0) for s, e in zip(starts, ends)])


# --------------------------------------------------------------------------
# Numerical behaviour
# --------------------------------------------------------------------------


@pytest.mark.parametrize("value", [0.1, -1 / 3, 1e10 + 0.1, 0.0])
def test_constant_window_is_exactly_zero(value):
    # Exact zeros, although the running sum still carries rounding error from
    # the values that have already left the window.
    ser = pd.Series([1e5, -7.3, value, value, value, value, 2.7])
    result = ser.rolling(3).var()
    assert result[4] == 0.0
    assert result[5] == 0.0
    assert result[6] > 0.0


def test_constant_window_with_missing_is_exactly_zero():
    ser = pd.Series([1e5, -7.3, 0.1, NaN, 0.1, 0.1, NaN, 0.1, 0.1])
    result = ser.rolling(4, min_periods=1).var()
    assert (result[5:] == 0.0).all()


def test_equal_but_not_consecutive_values_are_not_zero():
    # Three equal values in the window, but not all of the window.
    ser = pd.Series([1.0, 1.0, 5.0, 1.0, 1.0])
    check(ser.rolling(4).var(), [NaN, NaN, NaN, 4.0, 4.0])


def test_large_offset():
    ser = pd.Series([4.0, 7.0, 13.0, 16.0, 10.0]) + 1e9
    check(ser.rolling(3).var(), [NaN, NaN, 21.0, 21.0, 9.0])


def test_tiny_values_are_not_flushed_to_zero():
    values = [7e-10, 8e-10, 3e-10, 5e-10, 2e-10]
    check(pd.Series(values).rolling(2).var(), expected_fixed(values, 2), atol=0)


def test_no_drift_on_long_series():
    rng = np.random.default_rng(99)
    values = 1e6 + rng.normal(size=20_000)
    result = pd.Series(values).rolling(50).var().to_numpy()
    for end in (50, 1_000, 10_000, 20_000):
        expected = exact_var(values[end - 50 : end], 50)
        assert result[end - 1] == pytest.approx(expected, rel=1e-7)


@pytest.mark.parametrize("step", [2, 3])
def test_disjoint_windows_do_not_leak_rounding_error(step):
    # No overlap between windows, so the outlier must leave no trace.
    values = [1e16, 1.0, 2.0, 5.0, 3.0, 4.0, 8.0]
    ser = pd.Series(values)
    result = ser.rolling(2, min_periods=1, step=step).var()
    check(result, expected_fixed(values, 2, min_periods=1, step=step))


def test_time_gap_does_not_leak_rounding_error():
    index = pd.to_datetime(["2020-01-01", "2020-01-02", "2020-02-01", "2020-02-02"])
    ser = pd.Series([1e16, 1.0, 1.0, 2.0], index=index)
    assert ser.rolling("2D").var().iloc[-1] == 0.5


def test_rounding_error_is_cleared_when_window_empties():
    ser = pd.Series([1e10, 0.3, NaN, NaN, 2.0, 4.0])
    result = ser.rolling(2, min_periods=1).var()
    assert result.iloc[-1] == pytest.approx(2.0, rel=1e-5)


@pytest.mark.xfail(
    reason="pandas 2.3.3: rounding error from an outlier that has left the window "
    "is never cleared; the variance here is -9.0e15 instead of 0.5",
    strict=False,
)
def test_variance_not_negative_after_huge_outlier():
    result = pd.Series([1e16, 1.0, 2.0, 3.0, 4.0]).rolling(2).var()
    assert (result.dropna() >= 0).all()


@pytest.mark.xfail(
    reason="pandas 2.3.3: the mean's compensation term survives an all-NaN window; "
    "the variance here is -0.5 instead of 2.0",
    strict=False,
)
def test_huge_outlier_forgotten_when_window_empties():
    ser = pd.Series([1e16, 1.0, NaN, NaN, 2.0, 4.0])
    result = ser.rolling(2, min_periods=1).var()
    assert result.iloc[-1] == pytest.approx(2.0)


# --------------------------------------------------------------------------
# dtypes
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "dtype",
    ["int8", "uint8", "int64", "uint64", "float32", "Int64", "Float64", "object"],
)
def test_numeric_dtypes_give_float64(dtype):
    # Squared deviations overflow 8 bits, so data must be widened first.
    result = pd.Series([0, 100, 20, 120], dtype=dtype).rolling(2).var()
    tm.assert_series_equal(result, pd.Series([NaN, 5000.0, 3200.0, 5000.0]))


def test_bool():
    check(pd.Series([True, False, False]).rolling(2).var(), [NaN, 0.5, 0.0])


def test_nullable_missing_values():
    ser = pd.Series([1, 3, None, 5, 9], dtype="Int64")
    check(ser.rolling(2).var(), [NaN, 2.0, NaN, NaN, 8.0])


@pytest.mark.parametrize(
    "ser",
    [
        pd.Series(["a", "b", "c"]),
        pd.Series(pd.date_range("2020", periods=3)),
        pd.Series(pd.timedelta_range("1D", periods=3)),
    ],
    ids=["str", "datetime", "timedelta"],
)
def test_non_numeric_raises(ser):
    with pytest.raises(DataError, match="No numeric types to aggregate"):
        ser.rolling(2).var()


def test_numeric_only():
    check(pd.Series([1, 2, 4]).rolling(2).var(numeric_only=True), [NaN, 0.5, 2.0])
    with pytest.raises(NotImplementedError, match="does not implement numeric_only"):
        pd.Series(["a", "b"]).rolling(2).var(numeric_only=True)


# --------------------------------------------------------------------------
# Invalid arguments
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"window": -1}, "window must be an integer 0 or greater"),
        ({"window": 1.5}, "window must be an integer 0 or greater"),
        ({"window": "2D"}, "window must be an integer 0 or greater"),
        ({"window": 2, "min_periods": 3}, "min_periods 3 must be <= window 2"),
        ({"window": 2, "min_periods": -1}, "min_periods must be >= 0"),
        ({"window": 2, "min_periods": 1.5}, "min_periods must be an integer"),
        ({"window": 2, "closed": "middle"}, "closed must be"),
        ({"window": 2, "center": 1}, "center must be a boolean"),
        ({"window": 2, "step": -1}, "step must be >= 0"),
        ({"window": 2, "step": 1.5}, "step must be an integer"),
    ],
)
def test_invalid_rolling_arguments(kwargs, match):
    with pytest.raises(ValueError, match=match):
        pd.Series([1.0, 2.0, 3.0]).rolling(**kwargs).var()


def test_time_window_requires_monotonic_index():
    ser = pd.Series([1.0, 2.0, 3.0], index=TIMES[[0, 2, 1]])
    with pytest.raises(ValueError, match="index values must be monotonic"):
        ser.rolling("2D").var()


def test_time_window_rejects_step():
    ser = pd.Series(TIME_VALUES, index=TIMES)
    with pytest.raises(NotImplementedError, match="step is not supported"):
        ser.rolling("2D", step=2).var()


# --------------------------------------------------------------------------
# Relation to other entry points
# --------------------------------------------------------------------------


@pytest.mark.parametrize("ddof", [0, 1])
def test_std_is_square_root_of_var(ddof):
    roll = pd.Series([1.0, 2.0, NaN, 8.0, 16.0, 16.0]).rolling(3, min_periods=2)
    tm.assert_series_equal(roll.std(ddof=ddof), np.sqrt(roll.var(ddof=ddof)))


def test_agg():
    roll = pd.Series([1.0, 2.0, 4.0, 8.0]).rolling(2)
    check(roll.agg("var"), [NaN, 0.5, 2.0, 8.0])
    check(roll.agg("var", ddof=0), [NaN, 0.25, 1.0, 4.0])


def test_groupby_rolling_does_not_mix_groups():
    ser = pd.Series([1.0, 10.0, 2.0, 30.0, 4.0, 60.0])
    result = ser.groupby([0, 1, 0, 1, 0, 1]).rolling(2).var()
    check(result, [NaN, 0.5, 2.0, NaN, 200.0, 450.0])


def test_cython_engine_is_the_default():
    roll = pd.Series([1.0, 2.0, 4.0]).rolling(2)
    tm.assert_series_equal(roll.var(engine="cython"), roll.var())


@pytest.mark.skipif(
    importlib.util.find_spec("numba") is None, reason="numba is not installed"
)
@pytest.mark.parametrize("ddof", [0, 1])
def test_numba_engine(ddof):
    values = [1.0, 2.0, NaN, 8.0, 16.0, 16.0, 16.0, 3.0]
    result = pd.Series(values).rolling(3, min_periods=1).var(ddof=ddof, engine="numba")
    check(result, expected_fixed(values, 3, min_periods=1, ddof=ddof))
