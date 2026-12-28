from astropy import units as u
from astropy.coordinates import CylindricalRepresentation, PhysicsSphericalRepresentation
from astropy.tests.helper import assert_quantity_allclose


def test_existing():
    cyl = CylindricalRepresentation(0 * u.kpc, 23.5 * u.deg, 3 * u.kpc)
    sph = cyl.represent_as(PhysicsSphericalRepresentation)
    assert_quantity_allclose(sph.r, 3 * u.kpc)
    assert_quantity_allclose(sph.theta, 0 * u.deg)
    assert cyl.phi == 23.5 * u.deg
