from itertools import product
from grid import relation
import pandas as pd

inputs = [
    (earlier, list(window))
    for n in [2, 3, 4]
    for earlier in [1.0, 10.0, 100.0, 1000.0, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12]
    for window in product([1.0, 2.0, 4.0], repeat=n)
    if len(set(window)) >= 2
]


@relation("pandas-rolling-variance", inputs, 1e-3)
def test_rule(source):
    followup, (earlier, window) = source
    if followup:
        return pd.Series(window).rolling(len(window)).var().iloc[-1]
    return pd.Series([earlier] + window).rolling(len(window)).var().iloc[-1]
