"""Paired library tests. Only JSON values reach the libraries."""

import json
import math
from pathlib import Path
import sys
import warnings

import numpy as np


def number(x):
    return type(x) in (float, int) and abs(x) <= 1e12


def vector(x, missing=False):
    assert isinstance(x, list) and 1 <= len(x) <= 16
    assert all(number(i) or (missing and i is None) for i in x)
    return np.array(x, dtype=float)


def variance(values, window, ddof):
    import pandas as pd

    assert type(window) is int and 1 <= window <= len(values)
    assert type(ddof) is int and 0 <= ddof <= 4
    return pd.Series(vector(values, True)).rolling(window).var(ddof=ddof).iloc[-1]


def median(values):
    import pandas as pd

    vector(values, True)
    assert all(i is None or type(i) is int for i in values)
    frame = pd.DataFrame({"t": pd.to_timedelta(values, unit="s")})
    return frame.groupby(lambda _: 0).median().iloc[0, 0].total_seconds()


def mean(values, weights, dtype, skipna):
    import xarray as xr

    assert dtype in ("int8", "uint8", "int16", "int32", "int64", "float64")
    assert type(skipna) is bool or skipna is None
    v, w = vector(values, True), vector(weights)
    assert len(v) == len(w)
    cast = w.astype(dtype)
    assert (cast == w).all()
    return xr.DataArray(v).weighted(xr.DataArray(cast)).mean(skipna=skipna).item()


def quantile(values, weights, q):
    assert number(q) and 0 <= q <= 1 and len(values) == len(weights)
    return np.quantile(vector(values), q, weights=vector(weights), method="inverted_cdf")


def clip(values, slope, intercept, clip):
    from astropy.visualization import LinearStretch

    assert number(slope) and number(intercept) and type(clip) is bool
    assert len(values) == 1
    return LinearStretch(slope, intercept)(vector(values), clip=clip)[0]


def limits(values, mask):
    from astropy.visualization import MinMaxInterval

    assert isinstance(mask, list) and len(values) == len(mask)
    assert all(type(b) is bool for b in mask)
    return MinMaxInterval().get_limits(np.ma.array(vector(values), mask=mask))


# Each row has an error control and an ordinary control.
CASES = {
    "variance": (variance, (([1e7, 1, 2, 1], 3, 1), 1 / 3), (([1, 3], 2, 1), 2)),
    "median": (median, (([1, 9, None],), 5), (([1, 3],), 2)),
    "mean": (mean, (([1, 1], [128, 129], "uint8", None), 1),
             (([1, 2], [1, 1], "int64", None), 1.5)),
    "quantile": (quantile, (([0, 1, 2], [0, 0, 1], 0), 2),
                 (([0, 1], [1, 1], 1), 1)),
    "clip": (clip, (([.75], 2, 0, True), 1), (([.25], 2, 0, True), .5)),
    "limits": (limits, (([1, 2, 10], [False, False, True]), [1, 2]),
               (([1, 2], [False, False]), [1, 2])),
}


def check(got, expected):
    def same(a, b):
        if b == "nan":
            return math.isnan(a)
        assert number(b)
        return abs(a - b) <= 1e-8 * max(1, abs(b))

    values = np.asarray(got, dtype=float).reshape(-1).tolist()
    assert len(values) == (2 if type(expected) is list else 1)
    target = expected if type(expected) is list else [expected]
    assert len(target) == len(values)
    ok = [same(a, b) for a, b in zip(values, target)]
    return ("match" if all(ok) else "miss"), ",".join(map(str, values))


def fields(items):
    result = {}
    for k, v in items:
        if k in result and json.dumps(result[k], sort_keys=True) != json.dumps(v, sort_keys=True):
            result["conflict"] = True
        result[k] = v
    return result


def entries(raw):
    try:
        data = json.loads(raw, object_pairs_hook=fields)
        if isinstance(data, list) and len(data) == 3:
            return data
    except ValueError:
        pass
    return [None] * 3


def run(fn, row):
    try:
        assert set(row) - {"quote"} == {"input", "expected", "reason"}
        assert isinstance(row["reason"], str) and row["reason"].strip()
        assert isinstance(row["input"], dict)
        return check(fn(**row["input"]), row["expected"])
    except (ValueError, TypeError, AssertionError, ArithmeticError, IndexError):
        return "unusable", "-"


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    name, side = sys.argv[1:3]
    fn, error, ordinary = CASES[name]
    for key, (args, value) in zip(("error", "ordinary"), (error, ordinary)):
        status, result = check(fn(*args), value)
        print(key, status, result)
        assert status == ("miss" if side == "old" and key == "error" else "match")
    if len(sys.argv) == 3:
        warnings.simplefilter("ignore")
        for record in json.loads(Path("answers", name + ".json").read_text()):
            for k, row in enumerate(entries(record["answer"]), 1):
                print(record["id"] + str(k), *run(fn, row))
