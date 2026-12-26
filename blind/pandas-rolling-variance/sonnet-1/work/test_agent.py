"""Tests for ``Series.rolling(window).var()``.

Expected values are either worked out by hand or computed by a brute-force
oracle that recomputes each window from scratch with ``np.var``.

Tests marked ``xfail(strict=True)`` document defects seen in pandas 2.3.3.
They assert the correct behaviour, so they start failing (XPASS) once fixed.
"""
import numpy as np
import pandas as pd
import pandas._testing as tm
import pytest
from pandas.api.indexers import BaseIndexer, FixedForwardWindowIndexer
from pandas.errors import DataError

NAN = np.nan


def window_var(chunk, min_periods, ddof):
    """Variance of one window, computed from scratch."""
    valid = chunk[np.isfinite(chunk)]  # rolling ops treat +/-inf as missing
    if len(valid) < max(min_periods, 1) or len(valid) <= ddof:
        return NAN
    return np.var(valid, ddof=ddof)


def oracle(values, window, min_periods=None, center=False, closed=None,
           step=None, ddof=1):
    """Integer windows: position i covers the `window` rows ending at i."""
    values = np.asarray(values, dtype=float)
    min_periods = window if min_periods is None else min_periods
    closed = closed or "right"
    shift = (window - 1) // 2 if center else 0
    out = []
    for i in range(0, len(values), step or 1):
        right = i + shift
        left = right - window  # excluded unless closed on the left
        first = left if closed in ("left", "both") else left + 1
        last = right if closed in ("right", "both") else right - 1
        chunk = values[max(first, 0):max(last + 1, 0)]
        out.append(window_var(chunk, min_periods, ddof))
    return np.array(out, dtype=float)


def random_series(n=60, seed=0, missing=0.2):
    rng = np.random.default_rng(seed)
    values = rng.normal(10, 5, n)
    values[rng.random(n) < missing] = NAN
    return pd.Series(values)


def check(result, expected, **kwargs):
    kwargs.setdefault("rtol", 1e-9)
    kwargs.setdefault("atol", 1e-9)
    np.testing.assert_allclose(result.to_numpy(), expected, **kwargs)


# Basic behaviour

def test_hand_computed():
    s = pd.Series([1, 2, 4, 7, 11])
    expected = pd.Series([NAN, NAN, 7 / 3, 19 / 3, 37 / 3])
    tm.assert_series_equal(s.rolling(3).var(), expected)


def test_preserves_index_and_name_and_does_not_mutate():
    s = pd.Series([1, 3, 8], index=list("xyz"), name="v")
    original = s.copy()
    expected = pd.Series([NAN, 2.0, 12.5], index=list("xyz"), name="v")
    tm.assert_series_equal(s.rolling(2).var(), expected)
    tm.assert_series_equal(s, original)


@pytest.mark.parametrize("window", [1, 2, 3, 7, 60, 100])
@pytest.mark.parametrize("min_periods", [None, 0, 1])
def test_window_and_min_periods(window, min_periods):
    s = random_series()
    result = s.rolling(window, min_periods=min_periods).var()
    check(result, oracle(s, window, min_periods))


@pytest.mark.parametrize("window", [2, 3, 4, 5])
@pytest.mark.parametrize("center", [False, True])
@pytest.mark.parametrize("closed", [None, "right", "left", "both", "neither"])
@pytest.mark.parametrize("step", [None, 1, 3])
def test_center_closed_step(window, center, closed, step):
    s = random_series(n=25)
    roll = s.rolling(window, min_periods=1, center=center, closed=closed,
                     step=step)
    result = roll.var()
    check(result, oracle(s, window, 1, center, closed, step))
    tm.assert_index_equal(result.index, s.index[::step or 1])


@pytest.mark.parametrize("ddof", [0, 1, 2, 3, 10])
def test_ddof(ddof):
    s = random_series()
    result = s.rolling(5, min_periods=1).var(ddof=ddof)
    check(result, oracle(s, 5, 1, ddof=ddof))


@pytest.mark.parametrize("ddof, expected", [(0, [0.0, 0.25]), (1, [NAN, 0.5])])
def test_single_observation(ddof, expected):
    s = pd.Series([3.0, 4.0])
    check(s.rolling(2, min_periods=1).var(ddof=ddof), expected)


def test_window_zero():
    s = pd.Series([1.0, 2.0])
    tm.assert_series_equal(s.rolling(0).var(), pd.Series([NAN, NAN]))


@pytest.mark.parametrize("values", [[], [NAN, NAN, NAN], [5.0]])
def test_degenerate_input(values):
    s = pd.Series(values, dtype=float)
    expected = pd.Series([NAN] * len(values), dtype=float)
    tm.assert_series_equal(s.rolling(2).var(), expected)


# Missing and non-finite values

def test_nan_counts_against_min_periods():
    s = pd.Series([1, NAN, 3, 5, 9])
    check(s.rolling(3, min_periods=2).var(), [NAN, NAN, 2, 2, 28 / 3])
    check(s.rolling(3).var(), [NAN, NAN, NAN, NAN, 28 / 3])


def test_recovers_after_all_nan_window():
    s = pd.Series([1, 2, NAN, NAN, NAN, 4, 8])
    check(s.rolling(2).var(), [NAN, 0.5, NAN, NAN, NAN, NAN, 8])


@pytest.mark.parametrize("inf", [np.inf, -np.inf])
def test_inf_is_treated_as_missing(inf):
    s = pd.Series([1, inf, 2, 3, 4])
    check(s.rolling(2).var(), [NAN, NAN, NAN, 0.5, 0.5])
    assert s.iloc[1] == inf  # input untouched


# Numerical behaviour

@pytest.mark.parametrize("value", [0.0, 7.1, -1 / 3, 1e15])
def test_constant_window_is_exactly_zero(value):
    s = pd.Series([1.0, 50.0, -20.0] + [value] * 6)
    result = s.rolling(4).var()
    assert (result.iloc[6:] == 0.0).all()


def test_constant_run_interrupted_by_nan_is_exactly_zero():
    s = pd.Series([1.0, 7.1, 7.1, NAN, 7.1])
    assert s.rolling(3, min_periods=2).var().iloc[-1] == 0.0


@pytest.mark.parametrize("offset", [1e6, 1e9, 1e12, -1e12])
def test_large_common_offset(offset):
    s = pd.Series(offset + np.arange(20.0))
    check(s.rolling(5).var().iloc[4:], np.full(16, 2.5))


def test_tiny_values():
    s = pd.Series([1e-10, 2e-10, 3e-10])
    check(s.rolling(3).var(), [NAN, NAN, 1e-20], atol=0)


def test_never_negative():
    rng = np.random.default_rng(1)
    s = pd.Series(1e8 + rng.normal(0, 1e-4, 2000))
    assert (s.rolling(3).var().dropna() >= 0).all()


def test_long_series_has_no_noticeable_drift():
    s = random_series(n=5000, seed=2)
    check(s.rolling(20, min_periods=2).var(), oracle(s, 20, 2), rtol=1e-8)


@pytest.mark.xfail(strict=True, reason="online add/remove update keeps the "
                   "rounding error of a large value after it leaves")
@pytest.mark.parametrize("spike", [1e5, 1e10, 1e15, 1e20])
def test_large_value_leaving_window(spike):
    s = pd.Series([spike, 1, 2, 3, 4, 5])
    check(s.rolling(3).var().iloc[3:], [1.0, 1.0, 1.0])


@pytest.mark.xfail(strict=True, reason="overflow leaves the running state "
                   "non-finite, so later ordinary windows are NaN")
def test_recovers_after_overflow():
    s = pd.Series([1e200, -1e200, 1, 2, 3])
    check(s.rolling(2).var().iloc[3:], [0.5, 0.5])


# Time-based windows

TIMES = pd.to_datetime(
    [f"2024-01-{d:02d}" for d in (1, 2, 3, 6, 7, 8, 12, 13, 20)]
)


@pytest.mark.parametrize("closed", [None, "right", "left", "both", "neither"])
@pytest.mark.parametrize("days", [1, 2, 3, 10])
def test_time_window(closed, days):
    s = pd.Series([3, 1, NAN, 8, 2, 9, 4, 4, 7], index=TIMES)
    width = pd.Timedelta(days=days)
    side = closed or "right"
    expected = []
    for t in TIMES:
        low = TIMES >= t - width if side in ("left", "both") else TIMES > t - width
        high = TIMES <= t if side in ("right", "both") else TIMES < t
        expected.append(window_var(s.to_numpy()[low & high], 1, 1))
    result = s.rolling(f"{days}D", closed=closed).var()  # min_periods is 1
    check(result, expected)
    tm.assert_index_equal(result.index, TIMES)


def test_time_window_timedelta_and_min_periods():
    s = pd.Series([1.0, 3.0, 7.0], index=TIMES[:3])
    result = s.rolling(pd.Timedelta("3D"), min_periods=3).var()
    check(result, [NAN, NAN, 28 / 3])


@pytest.mark.parametrize(
    "index, match",
    [
        (TIMES[[0, 2, 1]], "monotonic"),
        (pd.DatetimeIndex([TIMES[0], pd.NaT, TIMES[2]]), "NaT"),
    ],
)
def test_time_window_bad_index(index, match):
    with pytest.raises(ValueError, match=match):
        pd.Series([1.0, 2.0, 3.0], index=index).rolling("2D")


def test_time_window_rejects_step():
    with pytest.raises(NotImplementedError, match="step"):
        pd.Series([1.0, 2.0], index=TIMES[:2]).rolling("2D", step=2)


# Custom indexers

def test_forward_looking_indexer():
    s = pd.Series([1, 2, 4, 7, 11])
    indexer = FixedForwardWindowIndexer(window_size=3)
    check(s.rolling(indexer).var(), [7 / 3, 19 / 3, 37 / 3, NAN, NAN])


class ArrayIndexer(BaseIndexer):
    def get_window_bounds(self, num_values=0, min_periods=None, center=None,
                          closed=None, step=None):
        return self.starts, self.ends


@pytest.mark.parametrize(
    "starts, ends",
    [
        ([0, 2, 0, 3, 1, 4], [3, 6, 2, 5, 4, 6]),  # non-monotonic
        ([0, 0, 3, 3, 5, 5], [1, 2, 4, 5, 6, 6]),  # disjoint jumps
        ([0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5]),  # all empty
    ],
)
def test_arbitrary_window_bounds(starts, ends):
    s = pd.Series([5.0, 1.0, 9.0, NAN, 2.0, 2.0])
    indexer = ArrayIndexer(starts=np.array(starts, dtype=np.int64),
                           ends=np.array(ends, dtype=np.int64))
    expected = [window_var(s.to_numpy()[a:b], 1, 1) for a, b in zip(starts, ends)]
    check(s.rolling(indexer, min_periods=1).var(), expected)


# Dtypes

@pytest.mark.parametrize(
    "dtype",
    ["int8", "int64", "uint8", "float32", "Int64", "Float64", object],
)
def test_numeric_dtypes_give_float64(dtype):
    s = pd.Series([100, 120, 90, 110], dtype=dtype)
    expected = pd.Series([NAN, 200.0, 450.0, 200.0])
    tm.assert_series_equal(s.rolling(2).var(), expected)


def test_bool():
    s = pd.Series([True, False, False])
    check(s.rolling(2).var(), [NAN, 0.5, 0.0])


def test_nullable_missing():
    s = pd.Series([1, None, 3, 5], dtype="Int64")
    check(s.rolling(2, min_periods=1).var(), [NAN, NAN, NAN, 2.0])


@pytest.mark.parametrize(
    "s",
    [
        pd.Series(["a", "b"]),
        pd.Series(pd.date_range("2024", periods=2)),
        pd.Series(pd.timedelta_range("1D", periods=2)),
    ],
    ids=["str", "datetime", "timedelta"],
)
def test_non_numeric_raises(s):
    with pytest.raises(DataError, match="No numeric types"):
        s.rolling(2).var()


# Argument validation

@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"window": -1}, "window must be"),
        ({"window": 1.5}, "window must be"),
        ({"window": None}, "window must be"),
        ({"window": 2, "min_periods": 3}, "must be <= window"),
        ({"window": 2, "min_periods": -1}, "must be >= 0"),
        ({"window": 2, "min_periods": 1.5}, "must be an integer"),
        ({"window": 2, "center": "yes"}, "center must be"),
        ({"window": 2, "closed": "up"}, "closed must be"),
        ({"window": 2, "step": -1}, "step must be"),
        ({"window": 2, "step": 1.5}, "step must be"),
    ],
)
def test_invalid_rolling_arguments(kwargs, match):
    with pytest.raises(ValueError, match=match):
        pd.Series([1.0, 2.0]).rolling(**kwargs)


@pytest.mark.xfail(strict=True, raises=ZeroDivisionError,
                   reason="step=0 passes validation, then divides by zero")
def test_step_zero_raises_value_error():
    with pytest.raises(ValueError, match="step"):
        pd.Series([1.0, 2.0]).rolling(2, step=0).var()


def test_numeric_only_on_non_numeric_series():
    with pytest.raises(NotImplementedError, match="numeric_only"):
        pd.Series(["a"]).rolling(1).var(numeric_only=True)


def test_numeric_only_on_numeric_series():
    result = pd.Series([1.0, 3.0]).rolling(2).var(numeric_only=True)
    check(result, [NAN, 2.0])


# Consistency with related APIs

def test_matches_std_squared_and_dataframe():
    s = random_series()
    roll = s.rolling(6, min_periods=2)
    result = roll.var()
    check(result, roll.std().to_numpy() ** 2)
    tm.assert_series_equal(s.to_frame("a").rolling(6, min_periods=2).var()["a"],
                           result.rename("a"))


def test_numba_engine_matches_cython():
    pytest.importorskip("numba")
    s = random_series()
    roll = s.rolling(5, min_periods=2)
    check(roll.var(engine="numba", ddof=0), roll.var(ddof=0).to_numpy())
