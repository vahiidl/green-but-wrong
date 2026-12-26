"""Replays the example from https://github.com/pydata/xarray/issues/11867."""
import numpy as np
import xarray as xr

print("xarray", xr.__version__, "numpy", np.__version__)
a = xr.DataArray(np.ones(300), dims="pixel")
for t in ("uint8", "float64"):
    w = xr.DataArray(np.ones(300, dtype=t), dims="pixel")
    print(t, "sum_of_weights", a.weighted(w).sum_of_weights().item(), "mean", a.weighted(w).mean().item())
w = xr.DataArray(np.ones(300, dtype="uint8"), dims="pixel")
print("uint8 chunked mean", a.chunk(pixel=1).weighted(w.chunk(pixel=1)).mean().compute().item())
