# Fix: https://github.com/astropy/astropy/pull/17742
# astropy affected: 7.0.1 | repaired: 7.0.2
# Wrong value: 9.69627362219072e-10 rad
# uv run --python 3.12 --with astropy==7.0.1 --with numpy==2.2.0 --with pytest pytest astropy-refraction-units.py
# uv run --python 3.12 --with astropy==7.0.2 --with numpy==2.2.0 --with pytest pytest astropy-refraction-units.py

import pytest
from astropy import units as u
from erfa.ufunc import apio


def test_refraction_is_independent_of_polar_motion_units():
    """Changing the unit of polar motion preserves the refraction coefficient."""
    def coefficient(xp, a):
        zero = 0 * u.rad
        params = apio(zero, zero, zero, zero, 0 * u.m, xp, zero, a * u.rad, zero)
        return params["refa"].to_value(u.rad)

    motion = 1 * u.arcsec
    # Copying 2/10000 rad gives 0.0002 rad. Allow for unit conversion roundoff.
    assert coefficient(motion, 2e-4) == pytest.approx(0.0002, rel=1e-12, abs=1e-12)
    for unit, a in [(u.deg, 1e-4), (u.arcsec, 1e-4), (u.deg, 0)]:
        expected = coefficient(motion.to(u.rad), a)
        assert coefficient(motion.to(unit), a) == pytest.approx(expected, rel=1e-12, abs=1e-12)
