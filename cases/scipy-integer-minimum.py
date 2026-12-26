# Fix: https://github.com/scipy/scipy/pull/22628
# scipy affected: 1.15.3 | repaired: 1.16.0
# Wrong value: 9007199254740992 (0 after subtracting 2**53)
# uv run --python 3.12 --with scipy==1.15.3 --with numpy==2.2.0 --with pytest pytest scipy-integer-minimum.py
# uv run --python 3.12 --with scipy==1.16.0 --with numpy==2.2.0 --with pytest pytest scipy-integer-minimum.py

import numpy as np
from scipy.stats import tmin


def test_untrimmed_minimum_preserves_integer_offsets():
    """Adding a common integer shifts the untrimmed minimum by exactly that amount."""
    offset = 2**53
    counts = np.array([offset + 1, offset + 3], dtype=np.int64)
    # 9007199254740993 - 9007199254740992 = 1. Compare as integers:
    # converting both counts to float64 would hide the missing unit.
    assert int(tmin(counts)) - offset == 1

    for values, shift in [([3], 2**62), ([3, 2, 1], 2**53), ([2, 3], 2**62)]:
        sample = np.array(values, dtype=np.int64)
        assert int(tmin(sample + shift)) - shift == int(tmin(sample))
