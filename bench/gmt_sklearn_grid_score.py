from itertools import product
from grid import relation
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import GridSearchCV
search = lambda: GridSearchCV(DummyRegressor(strategy="constant", constant=0), {}, cv=[([0,1], [2,3])], scoring="neg_mean_squared_error", refit=False)

inputs = [
    (list(y), list(w))
    for y in product([0, 1, 3], repeat=2)
    for w in product([1, 3], repeat=2)
]


@relation("sklearn-grid-score", inputs, 1e-12)
def test_rule(source):
    followup, (y, w) = source
    if followup:
        return np.average(np.square(y), weights=w)
    return -search().fit(np.arange(4).reshape(-1, 1), [0,0] + y, sample_weight=np.array([1,1] + w)).best_score_
