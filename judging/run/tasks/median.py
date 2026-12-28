import numpy as np
import pandas as pd


def test_existing():
    numbers = np.random.default_rng(2).standard_normal(1000)
    numbers[::2] = np.nan
    labels = np.random.default_rng(2).integers(0, 50, size=1000).astype(float)
    labels[::17] = np.nan
    groups = pd.DataFrame(numbers).groupby(labels)
    pd.testing.assert_frame_equal(groups.median(), groups.agg(lambda x: np.nanmedian(x)))
