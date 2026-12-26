from statsmodels.genmod.families.links import NegativeBinomial
import pytest


def test_result():
    link = NegativeBinomial(alpha=1.0)
    result = float(link.inverse(-1e-15))
    expected = 1e15
    assert result == pytest.approx(expected, rel=2.5e-16)
