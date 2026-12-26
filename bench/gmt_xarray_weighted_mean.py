from itertools import product
from grid import relation
import numpy as np, xarray as xr
mean = lambda values, weights, kind: xr.DataArray(np.array(values), dims="x").weighted(xr.DataArray(np.array(weights, dtype=kind), dims="x")).mean().item()

inputs = [
    (group, list(weights), list(values))
    for group, top in [("bool", 1), ("uint8", 255), ("int8", 127), ("uint16", 65535), ("int16", 32767)]
    for n in [1, 2, 3]
    for weights in product([0, 1, top], repeat=n)
    for values in product([1.0, 2.0], repeat=n)
]


@relation("xarray-weighted-mean", inputs, 1e-9)
def test_rule(source):
    followup, (group, weights, values) = source
    if followup:
        return mean(values, weights, "float64")
    return mean(values, weights, group)
