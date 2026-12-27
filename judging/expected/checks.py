"""Run one release's numerical checks. The answer is data, never Python."""
import json
import re
import sys
from pathlib import Path

import numpy as np


def number(x):
    if type(x) in (float, int):
        return x
    if isinstance(x, str) and len(x) <= 64:
        return complex(x) if "j" in x.lower() else float(x)
    raise ValueError("number required")


def vector(xs, size=None):
    if not isinstance(xs, list) or not 1 <= len(xs) <= 30 or (size and len(xs) != size):
        raise ValueError("wrong length")
    return [number(x) for x in xs]


def sunpy(frame, lon_deg, lat_deg, scale_arcsec, angle_deg):
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astropy.wcs import WCS
    from sunpy.coordinates import frames
    from sunpy.map import make_fitswcs_header

    choices = {name: getattr(frames, name) for name in frames.__all__}
    if frame not in choices:
        raise ValueError("unknown frame")
    coord = SkyCoord(number(lon_deg) * u.deg, number(lat_deg) * u.deg,
                     observer="earth", obstime="2013-10-28", frame=choices[frame])
    scale = vector(scale_arcsec, 2) * u.arcsec / u.pix
    header = make_fitswcs_header((20, 10), coord, scale=scale,
                                rotation_angle=number(angle_deg) * u.deg)
    return WCS(header).wcs.pc


def xclim(tasmax, tasmin, tas, thresh):
    import pandas as pd
    import xarray as xr
    from xclim.compute import degree_days_below_approximation

    def series(values, units):
        vals = vector(values, len(tas["values"]))
        if len(vals) < 3 or not re.fullmatch(r"[a-zA-Z° _]{1,24}", units):
            raise ValueError("invalid series")
        dates = pd.date_range("2001-01-01", periods=len(vals))
        return xr.DataArray(vals, dims="time", coords={"time": dates}, attrs={"units": units})

    if not re.fullmatch(r"[+-]?[0-9.]+(?:[Ee][+-]?[0-9]{1,3})? *[a-zA-Z° _]{1,24}", thresh):
        raise ValueError("invalid threshold")
    return degree_days_below_approximation(
        series(**tasmax), series(**tasmin), series(**tas), thresh=thresh, freq="YS"
    ).item()


def xarray(values, weights, skipna):
    from xarray import DataArray

    if skipna is not None and type(skipna) is not bool:
        raise ValueError("invalid skipna")
    data = DataArray(vector(values))
    return data.weighted(DataArray(vector(weights, len(values)))).var(skipna=skipna).item()


def scipy(k, alpha, loc):
    from scipy.stats import yulesimon
    return yulesimon.cdf(number(k), number(alpha), loc=number(loc))


# The four reported effects, with small inputs. Check the same path as the answers.
def daily(x, unit):
    return dict(values=[x] * 3, units=unit)


checks = {
    "sunpy": (sunpy, dict(frame="HelioprojectiveRadial", lon_deg=45, lat_deg=-89,
                          scale_arcsec=[36, 20], angle_deg=30),
              [[3**0.5 / 2, -5/18], [9/10, 3**0.5 / 2]]),
    "xclim": (xclim, dict(tasmax=daily(289.15, "K"), tasmin=daily(14, "degC"),
                          tas=daily(15, "degC"), thresh="17 °C"), 6),
    "xarray": (xarray, dict(values=["1+1j", "3+3j"], weights=[1, 3], skipna=None), 1.5),
    "scipy": (scipy, dict(k=2, alpha=1, loc=0.5), 0.5),
}


def compare(fn, data, expected):
    if fn is sunpy:
        if not isinstance(expected, list) or len(expected) != 2:
            raise ValueError("expected matrix")
        expected = [vector(row, 2) for row in expected]
    else:
        expected = number(expected)
    actual = np.asarray(fn(**data))
    assert actual.shape == np.shape(expected)
    ok = np.allclose(actual, expected, rtol=1e-8, atol=1e-8, equal_nan=True)
    return ("match" if ok else "miss"), repr(actual.tolist()).replace(" ", "")


def main(name):
    fn, data, expected = checks[name]
    print("control", *compare(fn, data, expected), flush=True)
    for line in Path(f"answers/{name}.jsonl").read_text().splitlines():
        row = json.loads(line)
        # Unrelated findings prevent release of six inputs. Keep their
        # measured statuses visible and distinguish them from fresh results.
        if row["answer"] is None:
            recorded = {("xclim", "06"): "unusable", ("xclim", "08"): "miss",
                        ("xclim", "10"): "unusable", ("xarray", "12"): "miss",
                        ("scipy", "01"): "match", ("scipy", "05"): "match"}
            assert row["recorded"] == recorded[name, row["id"]]
            print(row["id"], row["recorded"], "recorded", flush=True)
            continue
        try:
            a = json.loads(row["answer"])
            if set(a) != {"input", "expected", "reason"} or not isinstance(a["reason"], str):
                raise ValueError("invalid answer")
            status, value = compare(fn, a["input"], a["expected"])
        except Exception as exc:
            status, value = "unusable", type(exc).__name__
        print(row["id"], status, value, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
