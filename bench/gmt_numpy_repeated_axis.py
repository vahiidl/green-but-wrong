from grid import relation
import numpy as np
image = np.ones((2, 2))

inputs = [(n, length) for n in [2, 3, 4] for length in [2, 3, 4]]


@relation("numpy-repeated-axis", inputs, 1e-12)
def test_rule(source):
    followup, (n, length) = source
    if followup:
        return np.fft.fftn(image, s=(n, length, 2), axes=(0, 0, 1))[0, 0].real
    return np.fft.rfftn(image, s=(n, length, 2), axes=(0, 0, 1))[0, 0].real
