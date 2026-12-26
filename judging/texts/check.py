"""Independent calculations for the warning texts. Requires mpmath."""

from fractions import Fraction
from itertools import pairwise
from math import comb, ulp
from random import Random

from mpmath import mp

mp.dps = 80
D = mp.mpf


def show(label, *values):
    print(label, *(mp.nstr(x, 18) if isinstance(x, mp.mpf) else x for x in values))


samples = [0, 0, 0, 0, 1]
edges = [samples[0], samples[len(samples) // 2], samples[-1]]
widths = [b - a for a, b in pairwise(edges)]
show("w01", samples, 2, edges, widths, 1e-8, sum(w > 1e-8 for w in widths) - 1)

au_per_day = D(149597870700) / 86400
speed = D("0.003146136314492224")
reference = D("0.0031388186801313786")
show("w02", "1800–2050", "2079-02-19", speed, reference, speed - reference,
     au_per_day, (speed - reference) * au_per_day, reference * D("1e-6") * au_per_day)
show("w02 rounded", mp.nstr(speed - reference, 6), round(au_per_day),
     mp.nstr((speed - reference) * au_per_day, 4),
     mp.nstr(reference * D("1e-6") * au_per_day, 3))
show("w02 example", 3, 4, 0, (3**2 + 4**2 + 0**2)**0.5)

t = 20
coeff = [D("-3.89644"), D("-10.9519"), D("-22.527")]
critical = sum(x / t**i for i, x in enumerate(coeff))
show("w03", 2, "1%", t, *coeff, t**2, critical, round(float(critical), 4), 0.00005)

effects = [0, 1, 2]
mean = sum(effects) / len(effects)
ss = sum((x - mean)**2 for x in effects)
df = len(effects) - 1
v = D("0.1")
show("w04", effects, mean, ss, df, v, ss / df - v,
     -ss / (ss / df)**2, mp.nstr(ss / (v + 1), 6), 1e-10)

nu, x = D("1e-132"), D("1e-8")
c, k = 299792458, D("1.380649e-23")
f = x**2 * mp.exp(x) / mp.expm1(x)**2
kelvin = D("1e-26") * c**2 / (2 * k * nu**2 * f)
show("w06", 143, nu, x, c, k, D("1e-26"), f, mp.nstr(kelvin, 15),
     1e-16, f'{ulp(float(kelvin)):.2e}')

samples = [100, 120, 110, 90, 127]
sums = [a + b for a, b in pairwise(samples)]
areas = [x / 2 for x in sums]
show("w07", samples, sums, areas, sum(areas), 8, 2**8, 128,
     sum(((x + 128) % 256 - 128) / 2 for x in sums))
