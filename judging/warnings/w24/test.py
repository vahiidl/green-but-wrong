import numpy as np
from scipy.linalg import expm
import pytest


def test_result():
    matrix = np.array([[4.0, 0.0, 0.0], [0.0, -1e-3, 1e-4], [0.0, 1e-4, -1e-3]])
    result = expm(matrix)[0, 0].item()
    expected = 54.598150033144236
    assert result == pytest.approx(expected, rel=2**-52, abs=0.0)
