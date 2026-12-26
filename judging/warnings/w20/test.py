import os
import xarray as xr

def test_result(tmp_path):
    path, replacement = tmp_path / "data.nc", tmp_path / "next.nc"
    xr.Dataset({"value": ("x", [0.0] * 4)}).to_netcdf(path)
    with xr.open_dataset(path, chunks={}) as data:
        first = data.persist()
    xr.Dataset({"value": ("x", [1.0] * 4)}).to_netcdf(replacement)
    os.utime(replacement, ns=(path.stat().st_mtime_ns,) * 2)
    replacement.replace(path)
    with xr.open_dataset(path, chunks={}) as second:
        result = (first.value + second.value).values[0].item()
    expected = 1.0
    assert result == expected
