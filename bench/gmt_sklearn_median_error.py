from itertools import product
from grid import relation
from sklearn.metrics import median_absolute_error as error

inputs = [list(errors) for n in [1, 2, 3, 4] for errors in product([1.0, 2.0, 3.0], repeat=n)]


@relation("sklearn-median-error", inputs, 1e-9)
def test_rule(source):
    followup, errors = source
    if followup:
        return error([0.0] * len(errors), errors)
    return error([0.0] * len(errors), errors, sample_weight=[1.0] * len(errors))
