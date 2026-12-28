import pandas as pd


def test_existing():
    result = pd.qcut([0, 0, 0, 0, 1, 2, 3], 3, duplicates="drop")
    expected = pd.IntervalIndex([pd.Interval(-0.001, 1), pd.Interval(1, 3)])
    pd.testing.assert_index_equal(result.categories, expected)
