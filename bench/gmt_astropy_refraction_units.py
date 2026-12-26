from grid import relation
from astropy import units as u
from erfa.ufunc import apio
zero = 0*u.rad
refraction = lambda xp, a: apio(zero, zero, zero, zero, 0*u.m, xp, zero, a*u.rad, zero)["refa"].to_value(u.rad)

inputs = [(unit, a) for unit in ['rad', 'deg', 'arcsec'] for a in [0, 1e-4, 2e-4]]


@relation("astropy-refraction-units", inputs, 1e-12)
def test_rule(source):
    followup, (unit, a) = source
    if followup:
        return refraction((1*u.arcsec).to(u.rad), a)
    return refraction((1*u.arcsec).to(getattr(u, unit)), a)
