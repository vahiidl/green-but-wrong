from hypothesis import given, strategies as st
from compare import close
from astropy import units as u
from erfa.ufunc import apio
zero = 0*u.rad
refraction = lambda xp, a: apio(zero, zero, zero, zero, 0*u.m, xp, zero, a*u.rad, zero)["refa"].to_value(u.rad)


@given(st.sampled_from(['rad', 'deg', 'arcsec']), st.sampled_from([0, 1e-4, 2e-4]))
def test_rule(unit, a):
    actual = refraction((1*u.arcsec).to(getattr(u, unit)), a)
    assert close(actual, refraction((1*u.arcsec).to(u.rad), a), 1e-12)
