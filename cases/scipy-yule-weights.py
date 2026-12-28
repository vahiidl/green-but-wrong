# Fix: https://github.com/scipy/scipy/pull/23110
# scipy affected: 1.15.3 | repaired: 1.16.0
# Wrong value: 0
# uv run --python 3.12 --with scipy==1.15.3 --with numpy==2.2.0 --with pytest pytest scipy-yule-weights.py
# uv run --python 3.12 --with scipy==1.16.0 --with numpy==2.2.0 --with pytest pytest scipy-yule-weights.py

import numpy as np
import pytest
from scipy.spatial.distance import cdist


def test_yule_distance_is_invariant_to_weight_scale():
    """Scaling all four joint counts by a positive factor preserves Yule distance."""
    def distance(weights):
        return cdist([[0, 0, 1, 1]], [[0, 1, 1, 0]], metric="yule", w=weights)[0, 0]

    # With half a count in each cell, 2bc/(ad + bc) = 2(1/4)/(1/4 + 1/4) = 1.
    # The binary scaling is exact. Only the final ratio needs rounding tolerance.
    assert distance(np.full(4, 0.5)) == pytest.approx(1, rel=1e-12, abs=0)
    # Giving each matching pair twice the weight gives 2*1*1/(2*2 + 1*1) = 0.4.
    assert distance([2, 1, 2, 1]) == pytest.approx(0.4, rel=1e-12, abs=0)
    for counts, scale in [([1, 2, 2, 1], 0.5), ([2, 1, 2, 1], 1.5)]:
        weights = np.array(counts)
        assert distance(weights * scale) == pytest.approx(distance(weights), rel=1e-12, abs=0)
