from itertools import product
from grid import relation
import pandas as pd, statistics

inputs = [
    (list(seconds), missing)
    for n in [1, 2, 3]
    for seconds in product([1, 3, 9], repeat=n)
    for missing in [0, 1, 2]
]


@relation("pandas-duration-median", inputs)
def test_rule(source):
    followup, (seconds, missing) = source
    if followup:
        return statistics.median(seconds)
    return pd.Series(pd.to_timedelta(seconds + [None] * missing, unit="s")).groupby(lambda row: 0).median().iloc[0].total_seconds()
