from itertools import product
from grid import relation
import numpy as np
from astropy.visualization import MinMaxInterval
interval = MinMaxInterval()

inputs = [
    (list(pixels), hidden)
    for n in [1, 2, 3]
    for pixels in product([1, 2], repeat=n)
    for hidden in [0, 2, 10]
]


@relation("astropy-masked-limit", inputs)
def test_rule(source):
    followup, (pixels, hidden) = source
    if followup:
        return interval.get_limits(pixels)[1]
    return interval.get_limits(np.ma.array(pixels+[hidden], mask=[False]*len(pixels)+[True]))[1]
