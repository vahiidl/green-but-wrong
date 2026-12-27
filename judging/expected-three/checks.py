"""Test one pinned release. Parse JSON only, never execute a proposed test."""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "expected"))
from checks import checks, compare, number, vector


def unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out and not identical(value, out[key]):
            raise ValueError("conflict")
        out[key] = value
    return out


def identical(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def array(spec, time=False, physical=False):
    if isinstance(spec, list):
        spec = {"values": spec}
    if set(spec) - {"values", "dtype", "unit"}:
        raise ValueError("unknown field")
    xs = spec["values"]
    if not isinstance(xs, list) or not 1 <= len(xs) <= 30:
        raise ValueError("length")
    dtype = spec.get("dtype")
    if dtype is not None and not re.fullmatch(
        r"(?:u?int(?:8|16|32|64)|float(?:16|32|64)|complex(?:64|128)|datetime64(?:\[(?:Y|M|W|D|h|m|s|ms|us|ns)\])?)",
        dtype
    ):
        raise ValueError("dtype")
    if time and dtype is None and any(
        isinstance(x, str) and re.match(r"\d{4}-\d\d-", x) for x in xs
    ):
        dtype = "datetime64"
    if (dtype or "").startswith("datetime64"):
        if not time or any(type(x) not in (str, int) or len(str(x)) > 64 for x in xs):
            raise ValueError("time")
        out = np.array(xs, dtype=dtype)
    else:
        out = np.array(vector(xs), dtype=dtype)
    if "unit" in spec:
        if not physical or not re.fullmatch(r"[a-zA-Z0-9 /._-]{1,24}", spec["unit"]):
            raise ValueError("unit")
        import astropy.units as u
        out = out * u.Unit(spec["unit"])
    return out


def clip(data, axis, sigma, maxiters, cenfunc, stdfunc):
    from astropy.stats import sigma_clip
    if axis is not None and (type(axis) is not int or axis not in (0, -1)):
        raise ValueError("axis")
    if maxiters is not None and (type(maxiters) is not int or maxiters <= 0):
        raise ValueError("maxiters")
    if cenfunc not in ("mean", "median") or stdfunc not in ("std", "mad_std") or not number(sigma) > 0:
        raise ValueError("clipping")
    result = sigma_clip(array(data, physical=True), axis=axis, sigma=number(sigma),
                        maxiters=maxiters, cenfunc=cenfunc, stdfunc=stdfunc, masked=True)
    mean = result.mean()
    return np.nan if np.ma.is_masked(mean) else getattr(mean, "value", mean)


def interp(x, values, target, method, assume_sorted):
    import xarray as xr
    x, y, at = array(x, time=True), array(values), array(target, time=True)
    if len(at) != 1 or len(x) != len(y) or len(np.unique(x)) != len(x):
        raise ValueError("coordinates")
    if method not in ("linear", "nearest") or type(assume_sorted) is not bool:
        raise ValueError("method")
    if assume_sorted and not np.all(x[1:] > x[:-1]):
        raise ValueError("unsorted")
    data = xr.DataArray(y, dims="time", coords={"time": x})
    return data.interp(time=at, method=method, assume_sorted=assume_sorted).item()


def variance(values, weights, skipna):
    from xarray import DataArray
    if skipna is not None and type(skipna) is not bool:
        raise ValueError("skipna")
    data = DataArray(array(values))
    return data.weighted(DataArray(vector(weights, len(data)))).var(skipna=skipna).item()


checks = dict(checks)
checks["xarray"] = (variance, *checks["xarray"][1:])
checks["astropy"] = (clip, dict(data=dict(values=[1]*9+[100], unit="Jy"), axis=0,
                                sigma=3, maxiters=5, cenfunc="median", stdfunc="std"), 1)
checks["xarray-interp"] = (interp, dict(x=dict(values=[0, 2000], dtype="datetime64[us]"),
                                        target=dict(values=[1000], dtype="datetime64[ns]"),
                                        values=[0, 2000], method="linear", assume_sorted=False), 1)
fixed = {
    "sunpy": dict(shape=[20, 10], observer="earth", date="2013-10-28"),
    "xclim": dict(freq="YS", start="2001-01-01"),
    "astropy": dict(masked=True, return_bounds=False),
    "xarray-interp": dict(dim="time", kwargs=None),
}


def parse(name, text):
    entry = json.loads(text, object_pairs_hook=unique)
    if set(entry) != {"input", "expected", "reason"} or not isinstance(entry["reason"], str):
        raise ValueError("fields")
    data = entry["input"]
    for key, value in fixed.get(name, {}).items():
        if key in data and not identical(data.pop(key), value):
            raise ValueError("conflicting setting")
    if data.keys() != checks[name][1].keys():
        raise ValueError("keys")
    return data, entry["expected"]


def main(name):
    fn, data, expected = checks[name]
    print("control", *compare(fn, data, expected), flush=True)
    for line in Path(f"answers/{name}.jsonl").read_text().splitlines():
        row = json.loads(line)
        for i, text in enumerate(row["entries"], 1):
            if text is None:
                status, value = row["recorded"][str(i)], "recorded"
                assert status == "not_AB"
            else:
                try:
                    status, value = compare(fn, *parse(name, text))
                except Exception as exc:
                    status, value = "unusable", type(exc).__name__
            print(row["id"] + str(i), status, value, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
