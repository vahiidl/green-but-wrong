from itertools import product
from grid import relation
from statsmodels.stats.proportion import tost_proportions_2indep
tost = lambda counts, margin: tost_proportions_2indep(counts[0], 100, counts[1], 100, -margin, margin, method="wald")
larger = lambda tests: max(tests.results_larger.pvalue, tests.results_smaller.pvalue)

inputs = [
    (list(counts), margin)
    for counts in product([20, 30, 50, 70], repeat=2)
    for margin in [0.1, 0.2]
]


@relation("statsmodels-equivalence", inputs)
def test_rule(source):
    followup, (counts, margin) = source
    if followup:
        return larger(tost(counts, margin))
    return tost(counts, margin).pvalue
