from itertools import product
from grid import relation
import dask.dataframe as dd, pandas as pd
prices = pd.Series([2, 5, 11], index=[0, 1, 2])
partition = lambda s, n: dd.from_pandas(s, npartitions=n)

inputs = [
    (list(order), parts)
    for n in [2, 3]
    for order in product([0, 2], repeat=n)
    for parts in [1, 2]
]


@relation("dask-lookup-partitions", inputs)
def test_rule(source):
    followup, (order, parts) = source
    if followup:
        return prices.loc[order].sum()
    return partition(pd.Series(order), 2).map(partition(prices, parts), meta=("price", "int64")).compute(scheduler="synchronous").sum()
