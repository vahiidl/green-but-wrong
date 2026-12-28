import numpy as np


def test_existing():
    rng = np.random.default_rng(4321)
    values = rng.normal(size=102)
    counts = rng.integers(1, 10, size=102)
    for q in (0, .2, .5, .9, 1):
        weighted = np.quantile(values, q, weights=counts, method="inverted_cdf")
        expanded = np.quantile(np.repeat(values, counts), q, method="inverted_cdf")
        np.testing.assert_allclose(weighted, expanded)
