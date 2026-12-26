from scipy.stats import fisk
import pytest


def test_result():
    value = 1e10
    result = float(fisk.sf(value, 2.0))
    expected = 1e-20
    assert result == pytest.approx(expected, rel=1e-7, abs=0.0)
