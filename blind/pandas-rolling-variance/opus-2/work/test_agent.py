"""Tests for ``Series.rolling(window).var()``.

Expected values are either written out by hand or come from ``exact_var``, which
evaluates the definition of the variance in rational arithmetic, one window at a
time.  It shares nothing with the online add/remove algorithm used by pandas.
"""
from datetime import timedelta
from fractions import Fraction

import numpy as np
import pandas as pd
import pandas.testing as tm
import pytest
from pandas.api.indexers import (
    BaseIndexer,
    FixedForwardWindowIndexer,
    VariableOffsetWindowIndexer,
)
from pandas.errors import DataError

nan = np.nan
SQUARES = [1.0, 2.0, 4.0, 8.0, 16.0]


# ---------------------------------------------------------------- helpers


def exact_var(window, min_periods, ddof=1):
    """Variance of the finite values in ``window``, correctly rounded."""
    vals = [Fraction(float(x)) for x in window if np.isfinite(x)]
    n = len(vals)
    if n < max(min_periods, 1) or n <= ddof:
        return nan
    mean = sum(vals) / n
    return float(sum((x - mean) ** 2 for x in vals) / (n - ddof))


def expected_var(
    values, window, min_periods=None, ddof=1, closed="right", center=False, step=1
):
    """Brute-force rolling variance for an integer window."""
    if min_periods is None:
        min_periods = window
    out = []
    for i in range(0, len(values), step):
        last = i + (window - 1) // 2 if center else i
        first = last - window + 1
        if closed in ("left", "both"):
            first -= 1
        if closed in ("left", "neither"):
            last -= 1
        members = [values[j] for j in range(first, last + 1) if 0 <= j < len(values)]
        out.append(exact_var(members, min_periods, ddof))
    return np.array(out)


def check(result, expected, rtol=1e-10, atol=1e-12):
    """Compare values (NaN positions included) and the result dtype."""
    assert isinstance(result, pd.Series)
    assert result.dtype == np.float64
    np.testing.assert_allclose(result.to_numpy(), expected, rtol=rtol, atol=atol)


@pytest.fixture
def ser():
    return pd.Series(SQUARES)


@pytest.fixture
def noisy():
    """Random data with isolated NaNs, a NaN run longer than most windows, ties."""
    rng = np.random.default_rng(42)
    values = rng.normal(scale=3, size=80).round(1)
    values[rng.choice(80, size=10, replace=False)] = nan
    values[30:38] = nan
    values[50:56] = 1.1
    return values


# ---------------------------------------------------------------- basic values


@pytest.mark.parametrize(
    "window, expected",
    [
        (2, [nan, 0.5, 2, 8, 32]),
        (3, [nan, nan, 7 / 3, 28 / 3, 112 / 3]),
        (5, [nan, nan, nan, nan, 37.2]),
        (6, [nan] * 5),
        (1, [nan] * 5),  # one observation, ddof=1
        (0, [nan] * 5),
    ],
)
def test_known_values(ser, window, expected):
    check(ser.rolling(window).var(), expected)


@pytest.mark.parametrize("window", [2, 3, 7, 20, 80])
@pytest.mark.parametrize("min_periods", [None, 1, 2])
@pytest.mark.parametrize("ddof", [0, 1, 2])
def test_matches_definition(noisy, window, min_periods, ddof):
    result = pd.Series(noisy).rolling(window, min_periods=min_periods).var(ddof=ddof)
    check(result, expected_var(noisy, window, min_periods, ddof))


def test_full_window_equals_series_var(noisy):
    ser = pd.Series(noisy)
    result = ser.rolling(len(ser), min_periods=1).var()
    assert result.iloc[-1] == pytest.approx(ser.var())


def test_std_is_square_root_of_var(noisy):
    rolling = pd.Series(noisy).rolling(5, min_periods=2)
    check(rolling.std() ** 2, rolling.var())


def test_agg_and_dataframe_agree_with_series(ser):
    expected = ser.rolling(3).var()
    tm.assert_series_equal(ser.rolling(3).agg("var"), expected)
    frame = pd.DataFrame({"a": ser, "b": -2 * ser}).rolling(3).var()
    tm.assert_series_equal(frame["a"], expected, check_names=False)
    tm.assert_series_equal(frame["b"], 4 * expected, check_names=False)


# ---------------------------------------------------------------- ddof


@pytest.mark.parametrize(
    "ddof, expected",
    [
        (0, [nan, nan, 14 / 9, 56 / 9, 224 / 9]),
        (1, [nan, nan, 7 / 3, 28 / 3, 112 / 3]),
        (2, [nan, nan, 14 / 3, 56 / 3, 224 / 3]),
        (3, [nan] * 5),  # ddof == nobs
        (4, [nan] * 5),  # ddof > nobs must not give a negative divisor
    ],
)
def test_ddof(ser, ddof, expected):
    check(ser.rolling(3).var(ddof=ddof), expected)


def test_ddof_default_is_one(ser):
    tm.assert_series_equal(ser.rolling(3).var(), ser.rolling(3).var(ddof=1))


def test_single_observation_with_ddof_zero_is_zero(ser):
    check(ser.rolling(1).var(ddof=0), [0.0] * 5, atol=0)


def test_ddof_compares_with_non_missing_count():
    ser = pd.Series([1.0, nan, 3.0, 5.0])
    result = ser.rolling(3, min_periods=1).var(ddof=2)
    check(result, [nan] * 4)


@pytest.mark.parametrize("ddof", [None, "a"])
def test_non_integer_ddof_raises(ser, ddof):
    with pytest.raises(TypeError):
        ser.rolling(3).var(ddof=ddof)


# ---------------------------------------------------------------- min_periods


@pytest.mark.parametrize(
    "min_periods, expected",
    [
        (1, [nan, 0.5, 7 / 3, 28 / 3, 112 / 3]),
        (2, [nan, 0.5, 7 / 3, 28 / 3, 112 / 3]),
        (3, [nan, nan, 7 / 3, 28 / 3, 112 / 3]),
    ],
)
def test_min_periods(ser, min_periods, expected):
    check(ser.rolling(3, min_periods=min_periods).var(), expected)


def test_min_periods_zero_never_reports_an_empty_window():
    ser = pd.Series([nan, 1.0, nan, nan])
    check(ser.rolling(2, min_periods=0).var(ddof=0), [nan, 0, 0, nan])


# ---------------------------------------------------------------- missing / inf


def test_nan_blocks_window_by_default():
    ser = pd.Series([1, nan, 3, 4, 5, nan, 7])
    check(ser.rolling(3).var(), [nan, nan, nan, nan, 1, nan, nan])


def test_nan_is_skipped_when_min_periods_allows():
    # The window also empties completely and has to restart cleanly.
    ser = pd.Series([1, nan, 3, 4, 5, nan, nan, nan, 7, 9])
    result = ser.rolling(3, min_periods=2).var()
    check(result, [nan, nan, 2, 0.5, 1, 0.5, nan, nan, nan, 2])


def test_all_nan():
    check(pd.Series([nan] * 4).rolling(2, min_periods=1).var(), [nan] * 4)


@pytest.mark.parametrize("inf", [np.inf, -np.inf])
def test_infinity_is_treated_as_missing(inf):
    ser = pd.Series([1, inf, 2, 3, 4])
    check(ser.rolling(3).var(), [nan, nan, nan, nan, 1])
    check(ser.rolling(3, min_periods=2).var(), [nan, nan, 0.5, 0.5, 1])


# ---------------------------------------------------------------- closed / center / step


@pytest.mark.parametrize(
    "closed, expected",
    [
        (None, [nan, 0.5, 7 / 3, 28 / 3, 112 / 3]),
        ("right", [nan, 0.5, 7 / 3, 28 / 3, 112 / 3]),
        ("left", [nan, nan, 0.5, 7 / 3, 28 / 3]),
        ("both", [nan, 0.5, 7 / 3, 115 / 12, 115 / 3]),
        ("neither", [nan, nan, 0.5, 2, 8]),
    ],
)
def test_closed(ser, closed, expected):
    check(ser.rolling(3, min_periods=1, closed=closed).var(), expected)


def test_closed_neither_never_reaches_default_min_periods(ser):
    check(ser.rolling(3, closed="neither").var(), [nan] * 5)


@pytest.mark.parametrize(
    "window, min_periods, expected",
    [
        (3, None, [nan, 7 / 3, 28 / 3, 112 / 3, nan]),
        (3, 1, [0.5, 7 / 3, 28 / 3, 112 / 3, 32]),
        (4, None, [nan, nan, 115 / 12, 115 / 3, nan]),
    ],
)
def test_center(ser, window, min_periods, expected):
    check(ser.rolling(window, min_periods=min_periods, center=True).var(), expected)


@pytest.mark.parametrize("step", [1, 2, 3, 7, 100])
def test_step_keeps_every_nth_row(step):
    # step=3 and 7 leave gaps between windows: skipped values must not leak in.
    ser = pd.Series(np.arange(20.0) ** 2, index=np.arange(20) * 10, name="x")
    result = ser.rolling(2, step=step).var()
    tm.assert_series_equal(result, ser.rolling(2).var().iloc[::step])


@pytest.mark.parametrize("closed", ["left", "right", "both", "neither"])
@pytest.mark.parametrize("center", [False, True])
@pytest.mark.parametrize("step", [1, 2, 5, 9])
@pytest.mark.parametrize("window", [3, 4])
def test_window_options_combined(noisy, closed, center, step, window):
    result = (
        pd.Series(noisy)
        .rolling(window, min_periods=2, closed=closed, center=center, step=step)
        .var()
    )
    expected = expected_var(
        noisy, window, 2, closed=closed, center=center, step=step
    )
    check(result, expected)


# ---------------------------------------------------------------- time windows

DAYS = pd.to_datetime(
    ["2020-01-01", "2020-01-02", "2020-01-04", "2020-01-05", "2020-01-10"]
)


@pytest.mark.parametrize(
    "closed, expected",
    [
        (None, [nan, 0.5, 2, 8, nan]),
        ("right", [nan, 0.5, 2, 8, nan]),
        ("left", [nan, nan, 0.5, 2, nan]),
        ("both", [nan, 0.5, 7 / 3, 28 / 3, nan]),
        ("neither", [nan] * 5),
    ],
)
def test_time_window(closed, expected):
    ser = pd.Series(SQUARES, index=DAYS)
    result = ser.rolling("3D", closed=closed).var()
    check(result, expected)
    tm.assert_index_equal(result.index, ser.index)


@pytest.mark.parametrize("window", [timedelta(days=3), pd.offsets.Day(3), "72h"])
def test_time_window_spellings(window):
    ser = pd.Series(SQUARES, index=DAYS)
    check(ser.rolling(window).var(), [nan, 0.5, 2, 8, nan])


@pytest.mark.parametrize("unit", ["s", "ms", "us", "ns"])
def test_time_window_index_resolution(unit):
    ser = pd.Series(SQUARES, index=DAYS.as_unit(unit))
    check(ser.rolling("3D").var(), [nan, 0.5, 2, 8, nan])


@pytest.mark.parametrize("index", [DAYS - DAYS[0], DAYS.to_period("D")])
def test_time_window_other_index_types(index):
    ser = pd.Series(SQUARES, index=index)
    check(ser.rolling("3D").var(), [nan, 0.5, 2, 8, nan])


def test_time_window_min_periods():
    ser = pd.Series(SQUARES, index=DAYS)
    check(ser.rolling("4D", min_periods=3).var(), [nan, nan, 7 / 3, 28 / 3, nan])


def test_time_window_center():
    ser = pd.Series(SQUARES, index=DAYS)
    check(ser.rolling("3D", center=True).var(), [0.5, 0.5, 8, 8, nan])


def test_time_window_decreasing_index():
    ser = pd.Series(SQUARES, index=DAYS[::-1])
    check(ser.rolling("3D").var(), [nan, nan, 2, 8, 32])


def test_time_window_duplicate_timestamps():
    ser = pd.Series(SQUARES, index=[DAYS[0]] * 5)
    check(ser.rolling("1D").var(), [nan, 0.5, 7 / 3, 115 / 12, 37.2])


def test_time_window_invalid_index():
    with pytest.raises(ValueError, match="must be monotonic"):
        pd.Series(SQUARES, index=DAYS[[1, 0, 2, 3, 4]]).rolling("3D")
    with pytest.raises(ValueError, match="must not have NaT"):
        pd.Series([1.0, 2.0], index=[DAYS[0], pd.NaT]).rolling("3D")
    with pytest.raises(ValueError, match="window must be an integer"):
        pd.Series(SQUARES).rolling("3D")


def test_time_window_step_not_supported():
    with pytest.raises(NotImplementedError, match="step is not supported"):
        pd.Series(SQUARES, index=DAYS).rolling("3D", step=2)


# ---------------------------------------------------------------- custom indexers


class ExplicitIndexer(BaseIndexer):
    """Windows given directly as ``starts`` and ``ends``."""

    def get_window_bounds(
        self, num_values=0, min_periods=None, center=None, closed=None, step=None
    ):
        return np.array(self.starts, "int64"), np.array(self.ends, "int64")


def test_forward_window(ser):
    indexer = FixedForwardWindowIndexer(window_size=3)
    check(ser.rolling(indexer).var(), [7 / 3, 28 / 3, 112 / 3, nan, nan])
    check(
        ser.rolling(indexer, min_periods=2).var(), [7 / 3, 28 / 3, 112 / 3, 32, nan]
    )


def test_variable_offset_window():
    index = pd.date_range("2020-01-02", periods=5)  # Thursday to Monday
    indexer = VariableOffsetWindowIndexer(index=index, offset=pd.offsets.BDay(1))
    result = pd.Series(SQUARES, index=index).rolling(indexer, min_periods=1).var()
    # Saturday, Sunday and Monday look back to just after Friday or Thursday.
    starts = [
        next(j for j in range(i + 1) if index[j] > index[i] - pd.offsets.BDay(1))
        for i in range(5)
    ]
    check(result, [exact_var(SQUARES[s : i + 1], 1) for i, s in enumerate(starts)])


@pytest.mark.parametrize(
    "starts, ends",
    [
        ([2, 0, 1, 0, 3], [5, 2, 4, 5, 5]),  # neither bound is monotonic
        ([0, 0, 0, 0, 0], [5, 4, 3, 2, 1]),  # shrinking from the right
        ([3, 2, 1, 0, 0], [5, 5, 5, 5, 5]),  # growing to the left
        ([0, 0, 0, 0, 0], [1, 2, 3, 4, 5]),  # expanding
        ([0, 1, 2, 3, 4], [5, 5, 5, 5, 5]),  # shrinking from the left
        ([0, 0, 3, 3, 3], [2, 2, 3, 5, 5]),  # repeated and empty windows
    ],
)
def test_arbitrary_window_bounds(ser, starts, ends):
    indexer = ExplicitIndexer(starts=starts, ends=ends)
    result = ser.rolling(indexer, min_periods=1).var()
    check(result, [exact_var(SQUARES[s:e], 1) for s, e in zip(starts, ends)])


def test_indexer_with_wrong_number_of_windows_raises(ser):
    rolling = ser.rolling(ExplicitIndexer(starts=[0, 1], ends=[1, 2]), min_periods=1)
    with pytest.raises(ValueError, match="must be the same length"):
        rolling.var()


# ---------------------------------------------------------------- input and output types


@pytest.mark.parametrize(
    "dtype",
    ["int8", "uint8", "int64", "float32", "float64", "bool"]
    + ["Int64", "Float64", "boolean", "object"],
)
def test_numeric_dtypes_give_float64(dtype):
    # uint8 would wrap around on 0 - 1 without the conversion to float64
    ser = pd.Series([1, 0, 1, 1]).astype(dtype)
    check(ser.rolling(2).var(), [nan, 0.5, 0.5, 0])


def test_small_integers_do_not_overflow():
    ser = pd.Series([-128, 127, -128], dtype="int8")
    check(ser.rolling(2).var(), [nan, 32512.5, 32512.5])


@pytest.mark.parametrize("dtype", ["Int64", "Float64", "object"])
def test_none_and_na_are_missing(dtype):
    ser = pd.Series([1, None, 3, 5], dtype=dtype)
    check(ser.rolling(3, min_periods=2).var(), [nan, nan, 2, 2])


@pytest.mark.parametrize(
    "values",
    [
        ["a", "b", "c"],
        pd.date_range("2020", periods=3),
        pd.timedelta_range("1D", periods=3),
    ],
)
def test_non_numeric_raises(values):
    with pytest.raises(DataError, match="No numeric types to aggregate"):
        pd.Series(values).rolling(2).var()


def test_numeric_only(ser):
    tm.assert_series_equal(
        ser.rolling(2).var(numeric_only=True), ser.rolling(2).var()
    )
    with pytest.raises(NotImplementedError, match="numeric_only"):
        pd.Series(["a", "b"]).rolling(2).var(numeric_only=True)


@pytest.mark.parametrize("dtype", ["float64", "int64", "object"])
def test_empty_series(dtype):
    result = pd.Series([], dtype=dtype, name="x").rolling(2).var()
    check(result, [])
    assert result.name == "x"


def test_index_and_name_are_kept_and_input_is_unchanged():
    ser = pd.Series([1.0, np.inf, nan, 4.0], index=list("aabc"), name="x")
    original = ser.copy()
    result = ser.rolling(2).var()
    tm.assert_index_equal(result.index, ser.index)
    assert result.name == "x"
    tm.assert_series_equal(ser, original)


def test_rolling_object_can_be_reused(ser):
    rolling = ser.rolling(3)
    first = rolling.var()
    rolling.var(ddof=0)
    tm.assert_series_equal(rolling.var(), first)


# ---------------------------------------------------------------- argument validation


@pytest.mark.parametrize("window", [-1, 2.5, "2", None])
def test_invalid_window(ser, window):
    with pytest.raises(ValueError, match="window must be an integer 0 or greater"):
        ser.rolling(window)


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"min_periods": 3}, "min_periods 3 must be <= window 2"),
        ({"min_periods": -1}, "min_periods must be >= 0"),
        ({"min_periods": 1.5}, "min_periods must be an integer"),
        ({"closed": "middle"}, "closed must be"),
        ({"center": "yes"}, "center must be a boolean"),
        ({"step": -1}, "step must be >= 0"),
        ({"step": 1.5}, "step must be an integer"),
        ({"method": "columns"}, "method must be"),
    ],
)
def test_invalid_options(ser, kwargs, match):
    with pytest.raises(ValueError, match=match):
        ser.rolling(2, **kwargs)


def test_method_table_not_applicable(ser):
    with pytest.raises(ValueError, match="not applicable for Series"):
        ser.rolling(2, method="table").var()


# ---------------------------------------------------------------- engines


def test_cython_engine_is_the_default(ser):
    tm.assert_series_equal(ser.rolling(3).var(engine="cython"), ser.rolling(3).var())


@pytest.mark.parametrize("ddof", [0, 1])
def test_numba_engine_matches_cython(noisy, ddof):
    pytest.importorskip("numba")
    rolling = pd.Series(noisy).rolling(5, min_periods=2)
    result = rolling.var(ddof=ddof, engine="numba")
    check(result, rolling.var(ddof=ddof, engine="cython"))


# ---------------------------------------------------------------- numerical accuracy


@pytest.mark.parametrize("value", [0.1, 1e-9, 1e15 + 0.3, -7.7])
def test_constant_windows_are_exactly_zero(value):
    # Values that differ come first, so rounding residue is left to clean up.
    ser = pd.Series([value * 3, value * 2] + [value] * 6)
    result = ser.rolling(3).var()
    assert (result.iloc[2:4] > 0).all()
    assert (result.iloc[4:] == 0).all()


def test_constant_window_is_exactly_zero_across_nan():
    ser = pd.Series([0.3, 0.1, nan, 0.1, nan, 0.1])
    result = ser.rolling(4, min_periods=1).var()
    assert (result.iloc[4:] == 0).all()


def test_equal_values_that_are_not_the_whole_window_are_not_zero():
    ser = pd.Series([1.0, 1.0, 2.0, 1.0, 1.0, 1.0])
    check(ser.rolling(3).var(), [nan, nan, 1 / 3, 1 / 3, 1 / 3, 0])


@pytest.mark.parametrize("scale", [1e-100, 1e-6, 1e6, 1e100])
def test_scaling(noisy, scale):
    values = noisy * scale
    result = pd.Series(values).rolling(6, min_periods=2).var()
    check(result / scale**2, expected_var(values, 6, 2) / scale**2)


@pytest.mark.parametrize("offset, rtol", [(1e6, 1e-6), (1e9, 1e-3)])
def test_large_offset(offset, rtol):
    # The textbook E[x^2] - E[x]^2 has no correct digits left at 1e9.
    values = np.random.default_rng(0).normal(size=300) + offset
    check(pd.Series(values).rolling(7).var(), expected_var(values, 7), rtol=rtol)


def test_no_error_build_up_over_long_series():
    values = np.random.default_rng(1).normal(size=100_000)
    windows = np.lib.stride_tricks.sliding_window_view(values, 50)
    result = pd.Series(values).rolling(50).var().iloc[49:]
    check(result, windows.var(axis=1, ddof=1), rtol=1e-10)


def test_emptied_window_discards_rounding_residue():
    # Once only NaN is left, nothing of the large value may remain in the state.
    ser = pd.Series([1e10, 5, 7, nan, nan, nan, 1, 2, 4])
    result = ser.rolling(3, min_periods=2).var()
    check(result.iloc[4:], [nan, nan, nan, 0.5, 7 / 3])


def test_values_skipped_by_step_do_not_affect_accuracy():
    # Windows are rows 0, 4-6 and 10-12; the large values lie between them.
    values = [1, 2, 4, 1e10 / 3, 7.1, 3, 1, 2, 4, 1e9 / 7, 5, 3, 5, 6]
    result = pd.Series(values).rolling(3, step=6).var()
    check(result, [nan, exact_var([7.1, 3, 1], 3), 4 / 3])


# Known defects of the online algorithm. ``strict`` makes a fix show up as a failure.


@pytest.mark.xfail(
    strict=True, reason="precision lost to a large value survives its removal"
)
@pytest.mark.parametrize("large", [1e10, 1e16])
def test_window_recovers_after_large_value(large):
    values = [1.0, 2.0, large, 3.0, 4.0, 5.0, 6.0]
    result = pd.Series(values).rolling(3).var()
    check(result, expected_var(values, 3), rtol=1e-6)


@pytest.mark.xfail(
    strict=True, reason="variance can be negative after a large value has left"
)
def test_variance_is_never_negative():
    result = pd.Series([1.0, 2.0, 1e10, 3.0, 4.0, 5.0, 6.0]).rolling(3).var()
    assert (result.dropna() >= 0).all()


@pytest.mark.xfail(
    strict=True, reason="an overflowed sum of squares turns later windows into NaN"
)
def test_window_recovers_after_overflow():
    result = pd.Series([1e200, 1.0, 2.0, 3.0, 4.0]).rolling(3).var()
    assert result.iloc[-1] == pytest.approx(1.0)
