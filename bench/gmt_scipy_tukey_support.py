from grid import relation
from scipy.stats import tukeylambda

inputs = [(shape, scale) for shape in [0.25, 0.5, 1, 2] for scale in [1, 2]]


@relation("scipy-tukey-support", inputs)
def test_rule(source):
    followup, (shape, scale) = source
    if followup:
        return scale / shape
    return tukeylambda.support(shape, scale=scale)[1]
