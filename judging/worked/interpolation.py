# Report: https://github.com/pydata/xarray/issues/11946
# Fix: https://github.com/pydata/xarray/pull/11947
# xarray affected: 2026.9.0 | repaired: 2026.12.0
# Wrong value: 2010.0
# uv run --python 3.13 --with xarray==2026.9.0 --with numpy==2.5.5 --with pandas==3.1.2 --with scipy==1.18.1 --with pytest==8.4.2 pytest -q interpolation.py
# uv run --python 3.13 --with xarray==2026.12.0 --with numpy==2.5.5 --with pandas==3.1.2 --with scipy==1.18.1 --with pytest==8.4.2 pytest -q interpolation.py

import numpy as np
import xarray as xr


def reading_at(ticks, unit):
    times = np.array([0, 2000], dtype="datetime64[s]")
    readings = xr.DataArray([10.0, 4010.0], dims="time", coords={"time": times})
    target = np.array([ticks], dtype=f"datetime64[{unit}]")
    assert readings.time.dtype == np.dtype("datetime64[s]")
    assert target.dtype == np.dtype(f"datetime64[{unit}]")
    return readings.interp(time=target).item()


def test_one_second():
    # (4010 - 10) / 2000 = 2 per second. Add 2 to the initial 10.
    assert reading_at(1, "s") == 12.0


def test_one_thousand_milliseconds():
    # 1000 ms = 1 s, so the same calculation applies.
    assert reading_at(1000, "ms") == 12.0
