from scipy.stats import tukeylambda
import numpy as np


def test_existing():
    shape = 3.1321477856738267
    endpoints = tukeylambda.support(shape)
    np.testing.assert_equal(tukeylambda.cdf(endpoints, shape), [0., 1.])
    np.testing.assert_equal(tukeylambda.sf(endpoints, shape), [1., 0.])
    np.testing.assert_equal(tukeylambda.ppf([0., 1.], shape), endpoints)
    np.testing.assert_equal(tukeylambda.isf([0., 1.], shape), endpoints[::-1])
