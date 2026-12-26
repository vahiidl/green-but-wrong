import numpy as np
from scipy.stats import invwishart
import pytest


def test_result():
    scale = np.eye(2)
    result = float(invwishart(df=9, scale=scale).entropy())
    expected = -4.131083711786845
    assert result == pytest.approx(expected, abs=0.001)
