import numpy as np
from astropy.visualization import LinearStretch


def test_existing():
    data = np.linspace(-1., 2., 10)
    np.testing.assert_allclose(LinearStretch()(data, clip=True), np.clip(data, 0., 1.))
