import astropy.units as u
from astropy.constants import h, k_B
import pytest


def test_result():
    frequency = 1e-132 * u.Hz
    temperature = h * frequency / (k_B * 1e-8)
    conversion = u.thermodynamic_temperature(frequency, temperature.to(u.K))
    result = (1.0 * u.Jy / u.sr).to_value(u.K, equivalencies=conversion).item()
    expected = 3.2645524726985584e277
    assert result == pytest.approx(expected, rel=1e-16)
