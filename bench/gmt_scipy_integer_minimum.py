from itertools import product
from grid import relation
import numpy as np
from scipy.stats import tmin

inputs = [
    (list(values), offset)
    for n in [1, 2, 3]
    for values in product([1, 2, 3], repeat=n)
    for offset in [0, 2**53, 2**62]
]


@relation("scipy-integer-minimum", inputs)
def test_rule(source):
    followup, (values, offset) = source
    if followup:
        return tmin(values)
    return int(tmin(np.array(values, dtype=np.int64) + offset)) - offset
