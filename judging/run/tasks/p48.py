import numpy as np
from statsmodels.stats.proportion import confint_proportions_2indep, tost_proportions_2indep


def test_existing():
    sample = (7, 34, 1, 34)
    opts = dict(compare="diff", method="wald", correction=False)
    low, high = confint_proportions_2indep(*sample, alpha=0.1, **opts)
    result = tost_proportions_2indep(*sample, low, high, **opts)
    np.testing.assert_allclose(result.pvalue, 0.05, atol=1e-10)
