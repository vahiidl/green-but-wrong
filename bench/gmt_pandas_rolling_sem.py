from itertools import product
from grid import relation
import pandas as pd, statistics

inputs = [list(values) for n in [2, 3, 4] for values in product([-1, 0, 2], repeat=n)]


@relation("pandas-rolling-sem", inputs, 1e-12)
def test_rule(source):
    followup, values = source
    if followup:
        return statistics.stdev(values) / len(values)**0.5
    return pd.Series(values).rolling(len(values)).sem().iloc[-1]
