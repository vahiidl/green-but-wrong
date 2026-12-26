import astropy.units as u
from astropy.coordinates import SkyCoord
import pytest


def test_result():
    position = SkyCoord(
        160.78664 * u.deg, -0.000748 * u.deg,
        distance=0.99090158981895 * u.au, frame="heliocentrictrueecliptic"
    )
    result = float(position.icrs.ra.deg)
    expected = 162.268508642
    assert result == pytest.approx(expected)
