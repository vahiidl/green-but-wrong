import numpy as np
from scipy.interpolate import interp1d


def test_result():
    days = np.linspace(1, 366, 365)
    values = np.full((2, 365), 10.0)
    daily = interp1d(days, values, axis=-1)(np.arange(1, 367))
    result = daily.max().item()
    expected = 10.0
    assert result == expected
