from itertools import product
from grid import relation
from statsmodels.stats.multitest import fdrcorrection_twostage
adjusted = lambda p: fdrcorrection_twostage(p, alpha=0.05, method="bky")[1]

inputs = [
    list(p)
    for n in [2, 3, 4]
    for p in product([0.001, 0.1, 0.5], repeat=n)
    if len(set(p)) >= 2
]


@relation("statsmodels-fdr-order", inputs)
def test_rule(source):
    followup, p = source
    if followup:
        return adjusted(p[::-1])[-1]
    return adjusted(p)[0]
