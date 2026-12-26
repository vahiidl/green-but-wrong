import numpy as np
from scipy.optimize import differential_evolution
import pytest


def test_result():
    cost = lambda point: np.sum((point - 0.3) ** 2) + 1e5 * max(0.0, np.sum(point) - 2.0)
    bounds = [(-5, 5)] * 10
    result = float(differential_evolution(cost, bounds, maxiter=3, rng=1).fun)
    expected = 1.101685819126364
    assert result == pytest.approx(expected)
