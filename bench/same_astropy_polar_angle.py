from hypothesis import given, strategies as st
from compare import close
from astropy import units as u
from astropy.coordinates import CylindricalRepresentation as Cylinder, PhysicsSphericalRepresentation as Sphere


@given(st.sampled_from([1, 2]), st.sampled_from([10, 1e4, 1e6, 1e8]))
def test_rule(radius, height):
    actual = Cylinder(radius*u.m, 0*u.rad, height*u.m).represent_as(Sphere).represent_as(Cylinder).rho.to_value(u.m)
    assert close(actual, radius, 1e-8)
