import numpy as np


def test_existing():
    x = np.random.default_rng(0).random((30, 20, 10))
    np.testing.assert_allclose(np.fft.fftn(x)[:, :, :6], np.fft.rfftn(x), atol=1e-6)
