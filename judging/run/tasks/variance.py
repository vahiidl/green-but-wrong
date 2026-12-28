import pandas as pd


def test_existing():
    sample = pd.Series([99999999999999999, 1, 1, 2, 3, 1, 1])
    expected = pd.Series([float("nan"), 5e33, 0, .5, .5, 2, 0])
    pd.testing.assert_series_equal(sample.rolling(2).var(), expected)
