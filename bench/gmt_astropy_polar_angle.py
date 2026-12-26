from grid import relation
from astropy import units as u
from astropy.coordinates import CylindricalRepresentation as Cylinder, PhysicsSphericalRepresentation as Sphere

inputs = [(radius, height) for radius in [1, 2] for height in [10, 1e4, 1e6, 1e8]]


@relation("astropy-polar-angle", inputs, 1e-8)
def test_rule(source):
    followup, (radius, height) = source
    if followup:
        return radius
    return Cylinder(radius*u.m, 0*u.rad, height*u.m).represent_as(Sphere).represent_as(Cylinder).rho.to_value(u.m)
