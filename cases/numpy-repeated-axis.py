# Fix: https://github.com/numpy/numpy/pull/27471
# numpy affected: 2.1.1 | repaired: 2.1.2
# Wrong value: 4+0j
# uv run --python 3.12 --with numpy==2.1.1 --with pytest pytest numpy-repeated-axis.py
# uv run --python 3.12 --with numpy==2.1.2 --with pytest pytest numpy-repeated-axis.py

import numpy as np
import pytest


def test_real_fft_respects_repeated_axis_order():
    """The real and complex FFTs agree at the origin after two column transforms."""
    image = np.ones((2, 2))
    axes = (0, 0, 1)
    # Row sums [2, 2] padded to length four transform to [4, 2-2j, ...].
    # The next length-two transform starts with 4 + (2-2j) = 6-2j.
    # Allow for rounding in three double-precision transforms with complex roots of unity.
    result = np.fft.rfftn(image, s=(2, 4, 2), axes=axes)
    assert result[0, 0] == pytest.approx(6 - 2j, rel=1e-12, abs=0)
    assert result.shape == (2, 2)

    for lengths in [(2, 3, 2), (3, 3, 2), (4, 2, 2)]:
        real = np.fft.rfftn(image, s=lengths, axes=axes)
        full = np.fft.fftn(image, s=lengths, axes=axes)
        assert real.shape == full.shape == (lengths[0], 2)
        assert real[0, 0] == pytest.approx(full[0, 0], rel=1e-12, abs=0)
