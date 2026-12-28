import numpy as np
import dask.array as da


def test_existing():
    a = np.arange(1320, dtype=float).reshape((10, 11, 12))
    d = da.from_array(a, chunks=(4, 5, 6))
    result = da.cumprod(d, axis=0, method="sequential")
    np.testing.assert_allclose(result.compute(), np.cumprod(a, axis=0))
