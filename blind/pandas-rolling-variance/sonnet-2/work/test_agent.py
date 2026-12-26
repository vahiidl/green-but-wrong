"""Tests for ``Series.rolling(window).var()``.

Expected values come from ``statistics`` (exact rational arithmetic), not from
pandas or a floating-point reimplementation of its algorithm.

Tests marked ``xfail(strict=True)`` describe known inaccuracies (seen on pandas
2.3.3). They will start failing loudly if the behaviour is fixed.
"""
import math
import statistics

import numpy as np
import pandas as pd
import pandas.testing as tm
import pytest
from pandas.api.indexers import BaseIndexer, FixedForwardWindowIndexer

nan = np.nan
inf = np.inf

# Mixed signs, repeats, non-integers and isolated/consecutive missing values.
DATA = [3.0, -1.5, 4.0, 4.0, nan, 9.25, 2.0, -6.0, nan, nan, 5.0, 3.5, 8.0, 0.0]


def exact_var(values, min_periods, ddof=1):
    """Variance of one window, ignoring non-finite values."""
    valid = [float(v) for v in values if math.isfinite(v)]
    n = len(valid)
    if n < max(min_periods, 1) or n <= ddof:
        return nan
    if ddof == 1:
        return statistics.variance(valid)
    return statistics.pvariance(valid) * n / (n - ddof)


def expected_fixed(
    values, window, min_periods=None, ddof=1, center=False, closed="right", step=1
):
    min_periods = window if min_periods is None else min_periods
    offset = (window - 1) // 2 if center else 0
    result = []
    for i in range(0, len(values), step):
        right = i + offset
        first = right - window + (0 if closed in ("left", "both") else 1)
        last = right - (1 if closed in ("left", "neither") else 0)
        chunk = values[max(first, 0) : max(last + 1, 0)]
        result.append(exact_var(chunk, min_periods, ddof))
    return pd.Series(result, index=range(0, len(values), step), dtype="float64")


def check(result, expected, **kwargs):
    kwargs.setdefault("check_index_type", False)
    kwargs.setdefault("rtol", 1e-10)
    kwargs.setdefault("atol", 1e-12)
    tm.assert_series_equal(result, expected, **kwargs)


# --- Core behaviour ---------------------------------------------------------


def test_known_values():
    result = pd.Series([1.0, 2.0, 4.0, 7.0, 11.0]).rolling(3).var()
    check(result, pd.Series([nan, nan, 7 / 3, 19 / 3, 37 / 3]))


@pytest.mark.parametrize("window", [1, 2, 3, 5, 14, 20])
@pytest.mark.parametrize("ddof", [0, 1, 2])
def test_window_and_ddof(window, ddof):
    result = pd.Series(DATA).rolling(window, min_periods=0).var(ddof=ddof)
    check(result, expected_fixed(DATA, window, 0, ddof))


@pytest.mark.parametrize("min_periods", [None, 0, 1, 2, 3, 4])
def test_min_periods(min_periods):
    result = pd.Series(DATA).rolling(4, min_periods=min_periods).var()
    check(result, expected_fixed(DATA, 4, min_periods))


@pytest.mark.parametrize("window", [1, 2, 3, 4, 7])
@pytest.mark.parametrize("closed", ["right", "left", "both", "neither"])
@pytest.mark.parametrize("center", [False, True])
def test_center_and_closed(window, closed, center):
    roll = pd.Series(DATA).rolling(window, min_periods=1, center=center, closed=closed)
    expected = expected_fixed(DATA, window, 1, center=center, closed=closed)
    check(roll.var(), expected)


@pytest.mark.parametrize("step", [1, 2, 3, 20])
@pytest.mark.parametrize("center", [False, True])
def test_step(step, center):
    roll = pd.Series(DATA).rolling(3, min_periods=2, step=step, center=center)
    expected = expected_fixed(DATA, 3, 2, center=center, step=step)
    check(roll.var(), expected)


@pytest.mark.parametrize("seed", range(5))
def test_random_data_matches_exact(seed):
    values = np.random.default_rng(seed).normal(50, 10, 300).tolist()
    result = pd.Series(values).rolling(25).var()
    check(result, expected_fixed(values, 25), rtol=1e-9)


@pytest.mark.parametrize("ddof", [3, 4, 100])
def test_ddof_not_less_than_count_is_nan(ddof):
    result = pd.Series([1.0, 2.0, 4.0, 8.0]).rolling(3).var(ddof=ddof)
    check(result, pd.Series([nan] * 4))


@pytest.mark.parametrize("ddof, value", [(0, 0.0), (1, nan)])
def test_single_observation(ddof, value):
    result = pd.Series([5.0]).rolling(3, min_periods=1).var(ddof=ddof)
    check(result, pd.Series([value]))


def test_window_zero():
    result = pd.Series([1.0, 2.0, 3.0]).rolling(0).var()
    check(result, pd.Series([nan] * 3))


@pytest.mark.parametrize("values", [[], [nan, nan, nan]])
def test_empty_and_all_nan(values):
    result = pd.Series(values, dtype="float64").rolling(2, min_periods=0).var()
    check(result, pd.Series(values, dtype="float64"))


@pytest.mark.parametrize("value", [inf, -inf])
def test_infinity_is_treated_as_missing(value):
    values = [1.0, 2.0, value, 4.0, 7.0, 11.0]
    result = pd.Series(values).rolling(3, min_periods=2).var()
    check(result, expected_fixed(values, 3, 2))


# --- Mathematical properties ------------------------------------------------


@pytest.mark.parametrize("value", [0.0, 0.1, -7.3, 1e15])
def test_constant_series_is_exactly_zero(value):
    result = pd.Series([value] * 8).rolling(4).var()
    check(result, pd.Series([nan] * 3 + [0.0] * 5), check_exact=True)


def test_constant_run_after_varying_values_is_exactly_zero():
    result = pd.Series([0.1, 0.7, 0.3, 0.3, 0.3, 0.3]).rolling(3).var()
    assert result.iloc[-2:].tolist() == [0.0, 0.0]


@pytest.mark.parametrize(
    "shift",
    [
        -1000.0,
        1e9,
        pytest.param(
            1e15,
            marks=pytest.mark.xfail(strict=True, reason="rounding at large offset"),
        ),
    ],
)
def test_shift_invariance(shift):
    # Small integers stay exactly representable after these shifts.
    ser = pd.Series([1.0, 4.0, 2.0, 8.0, 5.0, 7.0, 3.0, 6.0])
    check((ser + shift).rolling(3).var(), ser.rolling(3).var(), rtol=1e-7)


@pytest.mark.parametrize("scale", [-3.0, 1e-20, 1e20])
def test_scaling(scale):
    ser = pd.Series(DATA)
    result = (ser * scale).rolling(4, min_periods=2).var()
    expected = ser.rolling(4, min_periods=2).var() * scale**2
    check(result, expected, atol=0)


def test_later_values_do_not_change_earlier_results():
    ser = pd.Series(DATA)
    full = ser.rolling(4, min_periods=2).var()
    prefix = ser.iloc[:8].rolling(4, min_periods=2).var()
    check(full.iloc[:8], prefix)


def test_result_is_never_negative():
    rng = np.random.default_rng(0)
    values = 1e8 + rng.choice([0.0, 1e-7], size=500)
    result = pd.Series(values).rolling(5).var().dropna()
    assert (result >= 0).all()


# --- Numerical robustness ---------------------------------------------------


@pytest.mark.parametrize(
    "outlier",
    [
        1e4,
        pytest.param(
            1e8, marks=pytest.mark.xfail(strict=True, reason="precision lost")
        ),
        pytest.param(
            1e15, marks=pytest.mark.xfail(strict=True, reason="precision lost")
        ),
        pytest.param(
            1e20, marks=pytest.mark.xfail(strict=True, reason="precision lost")
        ),
    ],
)
def test_accuracy_after_outlier_leaves_window(outlier):
    values = [outlier, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    result = pd.Series(values).rolling(3).var()
    check(result, expected_fixed(values, 3), rtol=1e-6)


@pytest.mark.xfail(strict=True, reason="overflow poisons all later windows")
def test_recovery_after_overflow():
    result = pd.Series([1e200, -1e200, 1.0, 2.0, 3.0, 4.0]).rolling(3).var()
    check(result.iloc[4:], pd.Series([1.0, 1.0], index=[4, 5]))


# --- Index-based windows ----------------------------------------------------


@pytest.mark.parametrize("closed", ["right", "left", "both", "neither"])
def test_time_window(closed):
    days = [1, 2, 3, 6, 7, 8, 12, 13]
    values = [1.0, 5.0, 2.0, nan, 9.0, 4.0, 3.0, 10.0]
    index = pd.to_datetime([f"2024-01-{d:02d}" for d in days])
    result = pd.Series(values, index=index).rolling("3D", closed=closed).var()

    expected = []
    for now in days:
        chunk = [
            v
            for d, v in zip(days, values)
            if (now - 3 <= d if closed in ("left", "both") else now - 3 < d)
            and (d < now if closed in ("left", "neither") else d <= now)
        ]
        expected.append(exact_var(chunk, 1))
    check(result, pd.Series(expected, index=index))


@pytest.mark.parametrize(
    "index",
    [
        pd.to_datetime(["2024-01-02", "2024-01-01", "2024-01-03"]),
        pd.DatetimeIndex(["2024-01-01", None, "2024-01-03"]),
    ],
    ids=["non-monotonic", "NaT"],
)
def test_time_window_rejects_bad_index(index):
    with pytest.raises(ValueError, match="index"):
        pd.Series([1.0, 2.0, 3.0], index=index).rolling("2D").var()


def test_forward_window_indexer():
    indexer = FixedForwardWindowIndexer(window_size=3)
    result = pd.Series(DATA).rolling(indexer, min_periods=2).var()
    expected = pd.Series([exact_var(DATA[i : i + 3], 2) for i in range(len(DATA))])
    check(result, expected)


def test_custom_indexer_with_jumping_windows():
    start = np.array([0, 2, 0, 2], dtype="int64")

    class Jumping(BaseIndexer):
        def get_window_bounds(
            self, num_values=0, min_periods=None, center=None, closed=None, step=None
        ):
            return start, start + 2

    values = [1.0, 3.0, 8.0, 20.0]
    result = pd.Series(values).rolling(Jumping(window_size=2)).var()
    expected = [exact_var(values[s : s + 2], 2) for s in start]
    check(result, pd.Series(expected))


# --- Types, metadata and errors ---------------------------------------------


@pytest.mark.parametrize(
    "dtype",
    ["int8", "int64", "uint64", "float32", "Int64", "Float64", "object"],
)
def test_numeric_dtypes_give_float64(dtype):
    result = pd.Series([1, 4, 2, 8], dtype=dtype).rolling(3).var()
    check(result, pd.Series([nan, nan, 7 / 3, 28 / 3]))


def test_bool_dtype():
    result = pd.Series([True, False, True, True]).rolling(2).var()
    check(result, pd.Series([nan, 0.5, 0.5, 0.0]))


def test_nullable_missing_value():
    result = pd.Series([1, pd.NA, 3, 5], dtype="Int64").rolling(3, min_periods=2).var()
    check(result, pd.Series([nan, nan, 2.0, 2.0]))


def test_preserves_index_and_name_without_mutating_input():
    ser = pd.Series([1.0, inf, 3.0], index=list("cab"), name="x")
    original = ser.copy()
    result = ser.rolling(2, min_periods=1).var()
    tm.assert_index_equal(result.index, ser.index)
    assert result.name == "x"
    tm.assert_series_equal(ser, original)


@pytest.mark.parametrize(
    "values",
    [["a", "b"], pd.date_range("2024", periods=2), pd.timedelta_range("1D", periods=2)],
    ids=["str", "datetime", "timedelta"],
)
def test_non_numeric_raises(values):
    with pytest.raises(pd.errors.DataError, match="No numeric types"):
        pd.Series(values).rolling(2).var()


def test_numeric_only():
    check(
        pd.Series([1.0, 3.0]).rolling(2).var(numeric_only=True),
        pd.Series([nan, 2.0]),
    )
    with pytest.raises(NotImplementedError, match="numeric_only"):
        pd.Series(["a"]).rolling(1).var(numeric_only=True)


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"window": -1}, "window must be"),
        ({"window": 1.5}, "window must be"),
        ({"window": 2, "min_periods": 3}, "min_periods 3 must be <= window"),
        ({"window": 2, "min_periods": -1}, "min_periods must be >= 0"),
        ({"window": 2, "min_periods": 1.5}, "min_periods must be an integer"),
        ({"window": 2, "closed": "bad"}, "closed must be"),
        ({"window": 2, "center": "yes"}, "center must be a boolean"),
        ({"window": 2, "step": -1}, "step must be >= 0"),
    ],
)
def test_invalid_arguments(kwargs, match):
    with pytest.raises(ValueError, match=match):
        pd.Series([1.0, 2.0, 3.0]).rolling(**kwargs).var()
