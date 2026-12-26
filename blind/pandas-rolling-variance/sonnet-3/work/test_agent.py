"""Tests for Series.rolling(window).var()."""

import numpy as np
import pandas as pd
import pandas.testing as tm
import pytest
from pandas.api.indexers import BaseIndexer
from pandas.errors import DataError

nan = np.nan
inf = np.inf


def reference_var(values, bounds, min_periods, ddof=1):
    """Compute each window independently, so no error carries between windows."""
    values = np.asarray(values, dtype="float64")
    out = []
    for start, end in bounds:
        window = values[start:end]
        window = window[np.isfinite(window)]
        if len(window) >= max(min_periods, 1) and len(window) > ddof:
            out.append(np.var(window, ddof=ddof))
        else:
            out.append(nan)
    return pd.Series(out, dtype="float64")


def trailing_bounds(n, window):
    return [(max(0, i + 1 - window), i + 1) for i in range(n)]


def check(result, expected, **kwargs):
    tm.assert_series_equal(result, pd.Series(expected, dtype="float64"), **kwargs)


# Basic values


def test_known_values():
    result = pd.Series([1, 2, 4, 7, 11]).rolling(3).var()
    check(result, [nan, nan, 7 / 3, 19 / 3, 37 / 3])


@pytest.mark.parametrize("window", [1, 2, 3, 7, 50, 60])
@pytest.mark.parametrize("ddof", [0, 1, 2])
@pytest.mark.parametrize("min_periods", [0, 1, None])
def test_matches_reference_with_missing_values(window, ddof, min_periods):
    rng = np.random.default_rng(1234)
    values = rng.normal(10, 5, 50)
    values[rng.random(50) < 0.2] = nan

    result = pd.Series(values).rolling(window, min_periods=min_periods).var(ddof=ddof)

    expected = reference_var(
        values,
        trailing_bounds(50, window),
        window if min_periods is None else min_periods,
        ddof,
    )
    tm.assert_series_equal(result, expected, rtol=1e-9, atol=1e-9)


def test_long_series_does_not_drift():
    values = np.random.default_rng(0).normal(0, 1, 20_000)
    result = pd.Series(values).rolling(10).var()
    expected = reference_var(values, trailing_bounds(len(values), 10), 10)
    tm.assert_series_equal(result, expected, rtol=1e-9, atol=1e-12)


# ddof, window size and min_periods


def test_default_ddof_is_one():
    roll = pd.Series([1.0, 3.0, 8.0]).rolling(2)
    tm.assert_series_equal(roll.var(), roll.var(ddof=1))


@pytest.mark.parametrize("ddof", [2, 3])
def test_ddof_not_below_count_gives_nan(ddof):
    result = pd.Series([1, 2, 4]).rolling(2).var(ddof=ddof)
    check(result, [nan, nan, nan])


@pytest.mark.parametrize("ddof, expected", [(0, [0.0] * 3), (1, [nan] * 3)])
def test_window_of_one(ddof, expected):
    check(pd.Series([1, 2, 4]).rolling(1).var(ddof=ddof), expected)


def test_window_of_zero():
    check(pd.Series([1, 2, 4]).rolling(0).var(), [nan, nan, nan])


def test_window_longer_than_series():
    ser = pd.Series([1, 2, 3])
    check(ser.rolling(5).var(), [nan, nan, nan])
    check(ser.rolling(5, min_periods=1).var(), [nan, 0.5, 1.0])


@pytest.mark.parametrize(
    "window, kwargs",
    [(-1, {}), (1.5, {}), (2, {"min_periods": 3}), (2, {"min_periods": -1})],
)
def test_invalid_arguments(window, kwargs):
    with pytest.raises(ValueError):
        pd.Series([1, 2, 3]).rolling(window, **kwargs).var()


# Constant windows


@pytest.mark.parametrize("constant", [0.0, 0.1, -7.3, 1e12 + 0.1])
def test_constant_series_is_exactly_zero(constant):
    result = pd.Series([constant] * 6).rolling(3).var()
    check(result, [nan, nan, 0, 0, 0, 0], check_exact=True)


def test_constant_run_after_varying_values_is_exactly_zero():
    result = pd.Series([0.1, 5.7, 0.3, 0.3, 0.3, 0.3]).rolling(3).var()
    assert result.iloc[4:].tolist() == [0.0, 0.0]


def test_result_is_never_negative():
    values = np.random.default_rng(7).choice([0.1, 0.1 + 1e-9, 1000.1], 2000)
    result = pd.Series(values).rolling(5).var()
    assert (result.dropna() >= 0).all()


# Non-finite values


@pytest.mark.parametrize("bad", [nan, inf, -inf])
def test_non_finite_is_treated_as_missing_and_recovers(bad):
    result = pd.Series([1, bad, 2, 3, 4]).rolling(2).var()
    check(result, [nan, nan, nan, 0.5, 0.5])


def test_all_nan_with_min_periods_zero():
    check(pd.Series([nan] * 3).rolling(2, min_periods=0).var(), [nan] * 3)


# Window placement


@pytest.mark.parametrize(
    "kwargs, expected",
    [
        ({"center": True}, [nan, 7 / 3, 19 / 3, 37 / 3, nan]),
        ({"closed": "left"}, [nan, nan, nan, 7 / 3, 19 / 3]),
        ({"closed": "both"}, [nan, nan, 7 / 3, 7.0, 46 / 3]),
        ({"closed": "neither"}, [nan] * 5),
        ({"step": 2}, [nan, 7 / 3, 37 / 3]),
    ],
)
def test_window_options(kwargs, expected):
    result = pd.Series([1, 2, 4, 7, 11]).rolling(3, **kwargs).var()
    index = range(0, 5, kwargs.get("step", 1))
    tm.assert_series_equal(result, pd.Series(expected, index=index, dtype="float64"))


def test_time_based_window():
    index = pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-05", "2020-01-06"])
    result = pd.Series([1.0, 3.0, 4.0, 10.0], index=index).rolling("2D").var()
    tm.assert_series_equal(result, pd.Series([nan, 2.0, nan, 18.0], index=index))


def test_custom_indexer_with_non_monotonic_bounds():
    class Indexer(BaseIndexer):
        def get_window_bounds(
            self, num_values=0, min_periods=None, center=None, closed=None, step=None
        ):
            start = np.array([2, 0, 3, 1, 0], dtype=np.int64)
            end = np.array([5, 3, 5, 4, 5], dtype=np.int64)
            return start, end

    values = [1, 2, 4, 7, 11]
    result = pd.Series(values).rolling(Indexer(), min_periods=1).var()
    bounds = [(2, 5), (0, 3), (3, 5), (1, 4), (0, 5)]
    tm.assert_series_equal(result, reference_var(values, bounds, 1))


# Types and metadata


@pytest.mark.parametrize(
    "dtype", ["int8", "uint64", "float32", "Int64", "Float64", "object"]
)
def test_numeric_dtypes_give_float64(dtype):
    result = pd.Series([1, 2, 4], dtype=dtype).rolling(2).var()
    check(result, [nan, 0.5, 2.0])


def test_nullable_missing_value():
    result = pd.Series([1, None, 3, 5], dtype="Int64").rolling(2).var()
    check(result, [nan, nan, nan, 2.0])


def test_bool_dtype():
    check(pd.Series([True, False, True]).rolling(2).var(), [nan, 0.5, 0.5])


@pytest.mark.parametrize(
    "values",
    [
        ["a", "b"],
        pd.to_datetime(["2020-01-01", "2020-01-02"]),
        pd.to_timedelta(["1D", "2D"]),
    ],
)
def test_unsupported_dtypes_raise(values):
    with pytest.raises(DataError):
        pd.Series(values).rolling(2).var()


def test_index_and_name_preserved_and_input_unchanged():
    ser = pd.Series([1.0, inf, 4.0], index=list("xyz"), name="price")
    original = ser.copy()
    result = ser.rolling(2, min_periods=1).var()
    assert result.name == "price"
    tm.assert_index_equal(result.index, ser.index)
    tm.assert_series_equal(ser, original)


def test_empty_series():
    check(pd.Series([], dtype="float64").rolling(3).var(), [])


def test_numeric_only():
    check(pd.Series([1, 2]).rolling(2).var(numeric_only=True), [nan, 0.5])
    with pytest.raises(NotImplementedError, match="numeric_only"):
        pd.Series(["a"]).rolling(2).var(numeric_only=True)


def test_numba_engine_matches_cython():
    pytest.importorskip("numba")
    roll = pd.Series([1.0, 2.0, nan, 4.0, 7.0, 11.0]).rolling(3, min_periods=2)
    tm.assert_series_equal(roll.var(engine="numba"), roll.var(engine="cython"))


# Numerical stability


@pytest.mark.parametrize("offset", [1e8, 1e12])
def test_large_common_offset(offset):
    result = pd.Series(offset + np.arange(1.0, 7.0)).rolling(3).var()
    check(result, [nan, nan, 1, 1, 1, 1], rtol=1e-9)


@pytest.mark.xfail(
    strict=True,
    reason="pandas 2.3.3 bug: a large value leaves rounding error in the running sum",
)
@pytest.mark.parametrize("outlier", [1e5, 1e9, -1e9, 1e15, 1e20])
def test_outlier_does_not_affect_later_windows(outlier):
    result = pd.Series([outlier, 1, 2, 3, 4, 7]).rolling(3).var()
    # Only windows which no longer contain the outlier are compared.
    expected = pd.Series([1.0, 1.0, 13 / 3], index=[3, 4, 5])
    tm.assert_series_equal(result.iloc[3:], expected, rtol=1e-9)


@pytest.mark.xfail(
    strict=True,
    reason="pandas 2.3.3 bug: overflow in one window turns all later results into NaN",
)
def test_overflow_does_not_affect_later_windows():
    result = pd.Series([1e200, 1, 2, 3, 4]).rolling(2).var()
    check(result.iloc[2:].reset_index(drop=True), [0.5, 0.5, 0.5])
