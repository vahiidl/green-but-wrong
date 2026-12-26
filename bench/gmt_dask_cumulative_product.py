from itertools import product
from grid import relation
import dask.array as da, numpy as np

inputs = [
    (list(factors), chunk)
    for n in [2, 3]
    for factors in product([1.0, 1.5, 2.5], repeat=n)
    for chunk in [1, 2]
]


@relation("dask-cumulative-product", inputs)
def test_rule(source):
    followup, (factors, chunk) = source
    if followup:
        return np.cumprod(factors, dtype=np.int64)[-1]
    return da.cumprod(da.from_array(np.array(factors), chunks=chunk), dtype=np.int64).compute()[-1]
