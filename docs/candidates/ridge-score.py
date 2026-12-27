# Recheck the correction to v1.0. This example is outside the case counts.
# Fix: https://github.com/scikit-learn/scikit-learn/pull/29842
# scikit-learn affected: 1.5.2 | repaired: 1.6.0
# Wrong value: -1.372549019607843
# uv run --python 3.12 --with scikit-learn==1.5.2 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest ridge-score.py
# uv run --python 3.12 --with scikit-learn==1.6.0 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest ridge-score.py

import numpy as np
import pytest
from sklearn.linear_model import Ridge, RidgeCV


def test_percentage_error_uses_original_targets():
    x = np.arange(4.0)[:, None]
    y = np.array([5., 5., 5., 6.])
    # Omit each row in turn. Use the other three rows' means mx and my.
    # With penalty 1, slope = sum((x-mx)*(y-my)) / (1 + sum((x-mx)**2)).
    # The four slopes are 1/3, (4/3)/(17/3), (5/3)/(17/3) and 0.
    # Predict my + slope*(x-mx) at the omitted x.
    expected = [14 / 3, 88 / 17, 94 / 17, 5]
    for i, prediction in enumerate(expected):
        keep = np.arange(4) != i
        fit = Ridge(alpha=1).fit(x[keep], y[keep])
        assert fit.predict(x[i:i+1])[0] == pytest.approx(prediction, rel=1e-10)

    # Divide each absolute error by its original target, average and negate.
    score = -(1 / 15 + 3 / 85 + 9 / 85 + 1 / 6) / 4
    model = RidgeCV(alphas=[1.0], scoring="neg_mean_absolute_percentage_error")
    # Allow for rounding in the solve and leave-one-out correction.
    assert model.fit(x, y).best_score_ == pytest.approx(score, rel=1e-10)
