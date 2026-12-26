# Fix: https://github.com/dask/dask/pull/12432
# dask affected: 2026.3.0 | repaired: 2026.6.0
# Wrong values: [nan, nan] instead of [11, 2], giving a total of 0 cents
# uv run --python 3.12 --with 'dask[dataframe]==2026.3.0' --with pandas==2.3.3 --with pyarrow==20.0.0 --with pytest pytest dask-lookup-partitions.py
# uv run --python 3.12 --with 'dask[dataframe]==2026.6.0' --with pandas==2.3.3 --with pyarrow==20.0.0 --with pytest pytest dask-lookup-partitions.py

import dask.dataframe as dd
import pandas as pd


def test_partitioned_lookup_preserves_each_price():
    """Partitioning preserves the price of each order.

    The orders come from another source than the catalog and have different contents.
    The catalog is complete and names each product once.
    """
    prices = pd.Series([2, 5, 11], index=[0, 1, 2])

    def lookup(order, parts):
        items = dd.from_pandas(pd.Series(order), npartitions=2)
        catalog = dd.from_pandas(prices, npartitions=parts)
        costs = items.map(catalog, meta=("price", "int64"))
        return costs.compute(scheduler="synchronous")

    # Products 2 and 0 cost 11 + 2 = 13 cents. Every cent counts exactly.
    costs = lookup([2, 0], 2)
    assert costs.tolist() == [11, 2], f"Total was {costs.sum()} cents"
    assert costs.sum() == 13
    for order, parts in [([0, 0], 2), ([2, 0, 2], 1), ([0, 2, 0], 2)]:
        assert lookup(order, parts).tolist() == prices.loc[order].tolist()
