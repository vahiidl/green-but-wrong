from grid import relation
from astropy.visualization import LinearStretch

inputs = [
    (slope, offset, pixel)
    for slope in [0.5, 1, 2]
    for offset in [-0.25, 0, 0.25]
    for pixel in [0.0, 0.5, 1.0]
]


@relation("astropy-linear-clip", inputs)
def test_rule(source):
    followup, (slope, offset, pixel) = source
    if followup:
        return min(1, max(0, pixel*slope + offset))
    return LinearStretch(slope=slope, intercept=offset)([pixel], clip=True)[0]
