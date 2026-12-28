# Fix: https://github.com/astropy/astropy/pull/17693
# astropy affected: 7.0.0 | repaired: 7.0.1
# Wrong value: 0 nrad
# uv run --python 3.12 --with astropy==7.0.0 --with numpy==2.2.0 --with pytest pytest astropy-polar-angle.py
# uv run --python 3.12 --with astropy==7.0.1 --with numpy==2.2.0 --with pytest pytest astropy-polar-angle.py

import pytest
from astropy import units as u
from astropy.coordinates import CylindricalRepresentation, PhysicsSphericalRepresentation


def test_spherical_round_trip_preserves_distance_from_axis():
    """The spherical round trip preserves radius at height-to-radius ratios up to 10⁸."""
    near_pole = CylindricalRepresentation(1 * u.m, 0 * u.rad, 1e8 * u.m)
    angle = near_pole.represent_as(PhysicsSphericalRepresentation).theta
    # atan(1/1e8) differs from 1e-8 rad by less than (1e-8)^3/3 rad.
    # 1e-8 * 1e9 = 10 nrad. Keep eight significant digits through the trig functions.
    assert angle.to_value(u.nrad) == pytest.approx(10, rel=1e-8)

    for radius, height in [(1, 10), (2, 1e6), (1, 1e8), (1e-13, 1e-5)]:
        point = CylindricalRepresentation(radius * u.m, 0 * u.rad, height * u.m)
        sphere = point.represent_as(PhysicsSphericalRepresentation)
        recovered = sphere.represent_as(CylindricalRepresentation)
        assert recovered.rho.to_value(u.m) == pytest.approx(radius, rel=1e-8, abs=0)
