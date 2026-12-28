import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, LeaveOneGroupOut
from sklearn.utils import shuffle


def test_existing():
    rng = np.random.RandomState(42)
    x = rng.rand(15, 30)
    y = rng.randint(0, 3, 15)
    w = rng.randint(0, 5, 15)

    def predict(a, b, weights=None):
        groups = np.repeat([0, 1, 2], [len(b), 15, 15])
        data = np.vstack([a, x, x])
        cv = list(LeaveOneGroupOut().split(data, groups=groups))
        model = GridSearchCV(Ridge(), {"alpha": [0.1, 1.0]}, cv=cv, error_score="raise")
        model.fit(data, np.hstack([b, y, y]), sample_weight=weights)
        return model.predict(x)

    repeated = predict(x.repeat(w, axis=0), y.repeat(w))
    a, b, weights = shuffle(x, y, w, random_state=0)
    weighted = predict(a, b, np.hstack([weights, np.ones(30, dtype=int)]))
    np.testing.assert_allclose(repeated, weighted)
