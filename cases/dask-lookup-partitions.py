# Fix: https://github.com/dask/dask/pull/12432
# dask affected: 2026.3.0 | repaired: 2026.6.0
# Wrong value: 0 cents
# uv run --python 3.12 --with 'dask[dataframe]==2026.3.0' --with pandas==2.3.3 --with pyarrow==20.0.0 --with pytest pytest dask-lookup-partitions.py
# uv run --python 3.12 --with 'dask[dataframe]==2026.6.0' --with pandas==2.3.3 --with pyarrow==20.0.0 --with pytest pytest dask-lookup-partitions.py

import dask.dataframe as dd
import pandas as pd


def test_partitioned_price_lookup_keeps_order_total():
    """Looking up prices in partitions gives the same total as a single lookup."""
    prices = pd.Series([2, 5, 11], index=[0, 1, 2])

    def total(order, parts):
        items = dd.from_pandas(pd.Series(order), npartitions=2)
        catalog = dd.from_pandas(prices, npartitions=parts)
        costs = items.map(catalog, meta=("price", "int64"))
        return costs.compute(scheduler="synchronous").sum()

    # Products 2 and 0 cost 11 + 2 = 13 cents. Every cent counts exactly.
    assert total([2, 0], 2) == 13
    for order, parts in [([0, 0], 2), ([2, 0, 2], 1), ([0, 2, 0], 2)]:
        assert total(order, parts) == prices.loc[order].sum()
