import numpy as np
import pandas as pd


def test_result():
    values = np.repeat(1.81, 1448)
    series = pd.Series(values)
    result = float(series.std(ddof=1))
    expected = 0.0
    assert result == expected
