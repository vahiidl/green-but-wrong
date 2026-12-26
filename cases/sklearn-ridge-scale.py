# Fix: https://github.com/scikit-learn/scikit-learn/pull/29842
# scikit-learn affected: 1.5.2 | repaired: 1.6.0
# Wrong value: -0.5833333333333329
# uv run --python 3.12 --with scikit-learn==1.5.2 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest sklearn-ridge-scale.py
# uv run --python 3.12 --with scikit-learn==1.6.0 --with numpy==2.2.6 --with scipy==1.15.3 --with pytest pytest sklearn-ridge-scale.py

import numpy as np
import pytest
from sklearn.linear_model import RidgeCV


def test_leave_one_out_predictions_shift_with_targets():
    """With a free intercept, shifting every target shifts every prediction equally."""
    # The rule needs predictions in the unit of the targets. Version 1.5 documented
    # the stored values as standardized, so there they did not shift.
    x = np.arange(4.0)[:, None]

    def predictions(y):
        model = RidgeCV(alphas=[1.0], scoring="neg_mean_squared_error",
                        store_cv_results=True)
        return model.fit(x, y).cv_results_[:, 0]

    # Excluding x=0 gives means 2 and 16/3, slope 1/(2+1), intercept 16/3 - 2/3.
    # Allow for rounding in the ridge solve and leave-one-out correction.
    assert predictions([5., 5., 5., 6.])[0] == pytest.approx(14 / 3, rel=1e-10)
    for y in (np.array([0., 1., 0., 1.]), np.array([1., 0., 0., 0.])):
        assert predictions(y + 5) == pytest.approx(predictions(y) + 5, rel=1e-10, abs=1e-12)
