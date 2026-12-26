from statsmodels.tsa.adfvalues import mackinnoncrit
import pytest


def test_result():
    observations = 20
    result = mackinnoncrit(N=2, nobs=observations)[0].item()
    expected = -4.5004
    assert result == pytest.approx(expected, abs=5e-5)
