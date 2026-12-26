from scipy.stats import barnard_exact
import pytest


def test_result():
    table = [[1, 4], [8, 2]]
    result = float(barnard_exact(table).pvalue)
    expected = 0.0428468017358812
    assert result == pytest.approx(expected)
