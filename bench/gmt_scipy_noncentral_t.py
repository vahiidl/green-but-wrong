from grid import relation
from scipy.special import nctdtr
from scipy.stats import nct

inputs = [
    (df, shift, probability)
    for df in [10, 300, 3000]
    for shift in [0, 3]
    for probability in [0.001, 0.002, 0.01, 0.5]
]


@relation("scipy-noncentral-t", inputs, 1e-6)
def test_rule(source):
    followup, (df, shift, probability) = source
    if followup:
        return probability
    return nctdtr(df, shift, nct.ppf(probability, df, shift))
