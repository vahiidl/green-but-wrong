import dask.dataframe as dd
import numpy as np
import pandas as pd
import pytest


def test_existing():
    base = pd.Series(np.arange(100, dtype="i2"))
    index = np.arange(0, 1000, 10, dtype="i2")
    mapper = pd.Series(np.random.RandomState(0).randint(50, size=len(index)), index=index)
    source = dd.from_pandas(base, npartitions=1, sort=False)
    mapping = dd.from_pandas(mapper, npartitions=1, sort=False)
    with pytest.warns(UserWarning, match="meta"):
        result = source.map(mapping)
    pd.testing.assert_series_equal(result.compute(), base.map(mapper))
