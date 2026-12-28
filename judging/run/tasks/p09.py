from astropy import units as u
from erfa.ufunc import apio
import numpy as np


def test_existing():
    result = apio((-3.01974337e-11 * u.rad).to(u.deg), 3.14540971 * u.rad,
                  -0.527800806 * u.rad, -1.2345856 * u.rad, (2738 * u.m).to(u.km),
                  2.47230737e-7 * u.rad, 1.82640464e-6 * u.rad,
                  0.000201418779 * u.rad, -2.36140831e-7 * u.rad)
    for name, value in [('along', -0.5278008060295996), ('eral', 2.6176089039704004),
                        ('refa', 0.000201418779), ('refb', -2.36140831e-7)]:
        np.testing.assert_allclose(result[name].to_value(u.rad), value, rtol=1e-12)
