from itertools import product
from grid import relation
import numpy as np
from sklearn.linear_model import BayesianRidge
x = np.array([[0.0], [1.0], [2.0], [4.0]])

inputs = [
    (list(y), weights)
    for y in product([0.0, 1.0, 3.0], repeat=4)
    for weights in [[1, 1, 1, 2], [1, 2, 1, 3]]
    if len(set(y)) >= 3
]


@relation("sklearn-bayesian-ridge", inputs, 1e-3)
def test_rule(source):
    followup, (y, weights) = source
    if followup:
        return BayesianRidge().fit(np.repeat(x, weights, axis=0), np.repeat(y, weights)).coef_[0]
    return BayesianRidge().fit(x, y, sample_weight=np.array(weights)).coef_[0]
