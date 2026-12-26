from hypothesis import given, strategies as st
from compare import close
import dask.dataframe as dd, pandas as pd
prices = pd.Series([2, 5, 11], index=[0, 1, 2])
partition = lambda s, n: dd.from_pandas(s, npartitions=n)


@given(st.lists(st.sampled_from([0, 2]), min_size=2, max_size=3), st.sampled_from([1, 2]))
def test_rule(order, parts):
    actual = partition(pd.Series(order), 2).map(partition(prices, parts), meta=("price", "int64")).compute(scheduler="synchronous").sum()
    assert close(actual, prices.loc[order].sum())
