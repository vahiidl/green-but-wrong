import pandas as pd


def test_existing():
    data = {"A": [0, 1, 2, 3, 4]}
    fixed = pd.DataFrame(data)
    timed = pd.DataFrame(data, index=pd.date_range("2020", periods=5))
    result = fixed.rolling(2, closed="right", min_periods=1).sem()
    expected = timed.rolling("2D", closed="right", min_periods=1).sem()
    pd.testing.assert_frame_equal(result, expected.reset_index(drop=True))
