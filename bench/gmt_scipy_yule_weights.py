from itertools import product
from grid import relation
import numpy as np
from scipy.spatial.distance import cdist
distance = lambda w: cdist([[0, 0, 1, 1]], [[0, 1, 1, 0]], metric="yule", w=w)[0, 0]

inputs = [
    (list(weights), scale)
    for weights in product([1, 2], repeat=4)
    for scale in [0.5, 1, 1.5]
]


@relation("scipy-yule-weights", inputs, 1e-12)
def test_rule(source):
    followup, (weights, scale) = source
    if followup:
        return distance(np.array(weights))
    return distance(np.array(weights) * scale)
