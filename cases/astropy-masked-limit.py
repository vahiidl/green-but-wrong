# Fix: https://github.com/astropy/astropy/pull/17927
# astropy affected: 7.0.1 | repaired: 7.0.2
# Wrong value: 10
# uv run --python 3.12 --with astropy==7.0.1 --with numpy==2.2.0 --with pytest pytest astropy-masked-limit.py
# uv run --python 3.12 --with astropy==7.0.2 --with numpy==2.2.0 --with pytest pytest astropy-masked-limit.py

import numpy as np
from astropy.visualization import MinMaxInterval


def test_masked_pixels_do_not_set_the_display_maximum():
    """Masking a pixel gives the same upper limit as removing it."""
    interval = MinMaxInterval()
    image = np.ma.array([1, 2, 10], mask=[False, False, True])
    # max(1, 2) = 2. Selecting an existing count introduces no rounding.
    assert interval.get_limits(image)[1] == 2

    for visible, hidden in [([1], 2), ([2, 1], 0), ([2, 2, 1], 10)]:
        pixels = np.ma.array([hidden, *visible], mask=[True] + [False] * len(visible))
        assert interval.get_limits(pixels)[1] == interval.get_limits(visible)[1]
