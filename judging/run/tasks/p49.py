import numpy as np
from statsmodels.stats.multitest import fdrcorrection_twostage


def test_existing():
    p = [0.0001, 0.0004, 0.0019, 0.0095, 0.0201, 0.0278, 0.0298, 0.0344, 0.0459,
         0.3240, 0.4262, 0.5719, 0.6528, 0.7590, 1.000]
    result = fdrcorrection_twostage(p, alpha=0.05, iter=False)
    np.testing.assert_almost_equal([0.047619, 0.0649], result[-1][:2], 3)
    assert result[0].sum() == 8
