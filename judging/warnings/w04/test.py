import numpy as np
from statsmodels.stats.meta_analysis import combine_effects
import pytest


def test_result():
    effects = np.array([0.0, 1.0, 2.0])
    variances = np.array([0.1, 0.1, 0.1])
    result = combine_effects(
        effects, variances, method_re="pm", tau2_start=1.0, atol=1e-10
    ).tau2
    expected = 0.9
    assert result == pytest.approx(expected, abs=1e-10)
