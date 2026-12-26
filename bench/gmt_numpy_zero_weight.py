from itertools import product
from grid import relation
import numpy as np

inputs = [list(weights) for n in [1, 2, 3] for weights in product([0, 1, 2], repeat=n)]


@relation("numpy-zero-weight", inputs)
def test_rule(source):
    followup, weights = source
    if followup:
        return np.repeat(np.arange(len(weights)+1), weights+[1]).min()
    return np.quantile(np.arange(len(weights)+1), 0, weights=weights+[1], method="inverted_cdf")
