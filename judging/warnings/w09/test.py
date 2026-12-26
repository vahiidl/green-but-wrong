import astropy.units as u
import pytest


def test_result():
    rest = 1e-160 * u.Hz
    frequency = rest * (1 - 3e-4)
    conversion = u.doppler_relativistic(rest)
    result = frequency.to_value(u.km / u.s, equivalencies=conversion).item()
    expected = 89.94
    assert result == pytest.approx(expected, rel=1.5e-4)
