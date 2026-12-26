# Fix: https://github.com/dask/dask/pull/12097
# dask affected: 2025.9.2 | repaired: 2025.10.0
# Wrong value: 3.75
# uv run --python 3.12 --with 'dask[array]==2025.9.2' --with pytest pytest dask-cumulative-product.py
# uv run --python 3.12 --with 'dask[array]==2025.10.0' --with pytest pytest dask-cumulative-product.py

import dask.array as da
import numpy as np


def test_cumprod_uses_integer_accumulator_across_chunks():
    """Chunked cumulative products must agree with NumPy for the same accumulator."""
    pair = da.from_array(np.array([1.5, 2.5]), chunks=1)
    # Truncate before multiplying, so 1 * 2 = 2.
    assert da.cumprod(pair, dtype=np.int64).compute()[-1] == 2

    # All factors are binary fractions and all products fit exactly in int64.
    for factors, size in [([2.5, 1.5], 1), ([1.5, 2.5, 2.5], 2)]:
        chunks = da.from_array(np.array(factors), chunks=size)
        result = da.cumprod(chunks, dtype=np.int64).compute()
        np.testing.assert_array_equal(result, np.cumprod(factors, dtype=np.int64))
