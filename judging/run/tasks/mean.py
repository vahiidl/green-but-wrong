import xarray as xr


def test_existing():
    values = xr.DataArray([1, 2])
    for weights, answer in (([4, 6], 1.6), ([1, 0], 1.), ([0, 0], float("nan"))):
        xr.testing.assert_equal(values.weighted(xr.DataArray(weights)).mean(), xr.DataArray(answer))
