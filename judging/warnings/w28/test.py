import numpy as np
import pytest


def test_result():
    first = np.repeat(1.81, 1448)
    second = np.repeat(0.576, 1448)
    result = np.corrcoef(first, second)[0, 1].item()
    expected = np.nan
    assert result == pytest.approx(expected, nan_ok=True)
