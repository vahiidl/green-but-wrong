from statsmodels.stats.proportion import multinomial_proportions_confint
import pytest


def test_result():
    counts = [50, 60, 700]
    limits = multinomial_proportions_confint(counts, alpha=1e-18, method="goodman")
    result = limits[0, 0].item()
    expected = 0.01888689
    assert result == pytest.approx(expected)
