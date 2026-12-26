from itertools import product
from grid import relation
import numpy as np
from sklearn.linear_model import RidgeCV
x = np.arange(4.0).reshape(-1, 1)
predict = lambda y: RidgeCV(alphas=[1.0], scoring="neg_mean_squared_error", store_cv_results=True).fit(x, y).cv_results_[0, 0]

inputs = [(list(y), shift) for y in product([0.0, 1.0], repeat=4) for shift in [0, 5]]


@relation("sklearn-ridge-scale", inputs, 1e-10)
def test_rule(source):
    followup, (y, shift) = source
    if followup:
        return predict(y) + shift
    return predict(np.array(y) + shift)
