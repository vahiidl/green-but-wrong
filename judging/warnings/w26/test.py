import numpy as np
from statsmodels.tools.eval_measures import maxabs


def test_result():
    observations = np.array([1, 2, 3], dtype=np.uint8)
    predictions = np.array([3, 2, 1], dtype=np.uint8)
    result = maxabs(observations, predictions).item()
    expected = 2
    assert result == expected
