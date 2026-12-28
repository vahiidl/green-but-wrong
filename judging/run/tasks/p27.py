from MDAnalysis import units
import numpy as np


def test_existing():
    for unit, ref in [("m/s", 1e-10 / 1e-12), ("nm/ps", 0.1), ("pm/ps", 1e2)]:
        np.testing.assert_almost_equal(units.convert(1, "A/ps", unit), ref)
