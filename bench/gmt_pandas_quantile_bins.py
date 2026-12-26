from grid import relation
import pandas as pd, numpy as np

inputs = [(n, step) for n in [2, 3, 4, 5, 6, 7, 8, 9, 10] for step in [1, 2, 10]]


@relation("pandas-quantile-bins", inputs)
def test_rule(source):
    followup, (n, step) = source
    if followup:
        return 2
    return np.count_nonzero(pd.qcut(np.arange(n+1) * step, n, labels=False) == 0)
