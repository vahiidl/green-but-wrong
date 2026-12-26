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
slope = -ss / (ss / df)**2
show("w04", effects, mean, ss, df, v, ss / df - v,
     slope, mp.nstr(ss / (v + 1), 6), 1e-10, 1e-10 / abs(slope))

nu, x = D("1e-132"), D("1e-8")
c, k = 299792458, D("1.380649e-23")
f = x**2 * mp.exp(x) / mp.expm1(x)**2
kelvin = D("1e-26") * c**2 / (2 * k * nu**2 * f)
reference = D("3.2645524726985584e277")
show("w06", 143, nu, x, c, k, D("1e-26"), f, mp.nstr(kelvin, 15),
     1e-16, mp.nstr(reference * D("1e-16"), 3), f'{ulp(float(kelvin)):.2e}')

samples = [100, 120, 110, 90, 127]
sums = [a + b for a, b in pairwise(samples)]
areas = [x / 2 for x in sums]
show("w07", samples, sums, areas, sum(areas), 8, 2**8, 128,
     sum(((x + 128) % 256 - 128) / 2 for x in sums))

old, new = [0.0] * 4, [1.0] * 4
show("w08", 4, old, new, old[0], new[0])

r = 1 - D("3e-4")
speed = D("299792.458") * (1 - r**2) / (1 + r**2)
show("w09", "1e-160", "3e-4", r, "299792.458", mp.nstr(speed, 10),
     89.94, mp.nstr(speed - D("89.94"), 7),
     D("89.94") * D("1.5e-4"), (1e-160)**2, ulp(1e-320))

# Integer seed initialization for the original MT19937 stream.
state = [0]
for i in range(1, 624):
    prev = state[-1]
    state.append((1812433253 * (prev ^ (prev >> 30)) + i) % 2**32)
rng = Random(0)
rng.setstate((3, (*state, 624), None))
points = [(rng.random(), rng.random()) for _ in range(100)]
neighbors = [{j for j, (u, v) in enumerate(points)
              if (x-u)**2 + (y-v)**2 <= 0.5**2} for x, y in points]
remaining = {i for i, group in enumerate(neighbors) if len(group) >= 5}
sizes = []
while remaining:
    start = len(remaining)
    todo = {remaining.pop()}
    while todo:
        added = neighbors[todo.pop()] & remaining
        remaining -= added
        todo |= added
    sizes.append(start - len(remaining))
show("w11", 0, len(points), points[0], 0.5, 0.5**2, 5,
     min(map(len, neighbors)), sizes, len(sizes))

df = 9
a = D(df) / 2
log_z = df * mp.log(2) + mp.log(mp.sqrt(mp.pi) * mp.gamma(a) * mp.gamma(a - 0.5))
log_det = -2 * mp.log(2) - mp.digamma(a) - mp.digamma(a - 0.5)
show("w12", 2, 3, df, a, a - 0.5, 6, 2 * df, mp.nstr(log_z, 8),
     mp.nstr(log_det, 7),
     mp.nstr(log_z + 6 * log_det + df, 7), 0.001, f"{(1 + 6) * 0.5e-6:.7f}")

n, center, limit = 10, D("0.3"), 2
x = D(limit) / n
show("w13", 3, n, center, limit, x, 100000, n * (x-center)**2,
     2 * (x-center), 2 * (x-center) + 100000)

x = D("1e10")
tail = 1 / (1 + x**2)
show("w15", 2, x, x**2, tail, D("1e-20"), D("1e-7"),
     D("1e-20") - tail, D("1e-20") * D("1e-7"),
     float(1 - tail), 1 - float(1 - tail))

targets = [5, 10, 7, 6, 13, 7, 3, 2, 10, 3]
ss = Fraction(sum(y*y for y in targets), 100)


def fold_score(values):
    total = 0.0
    for i in range(0, len(values), 2):
        a, b = values[i:i+2]
        total += (a*a + b*b) / 2
    return -total / 5


ys = [y / 10 for y in targets]
show("w16", 5, 2, len(ys), float(ss), float(-ss / len(ys)),
     fold_score(ys), fold_score(ys[::-1]), 999, 1000, (999 + 1) / 1000,
     1 / 1000, 14, 14 + 1, (14 + 1) / 1000)

z = D("-1e-15")
show("w17", 1, z, mp.nstr(1 / mp.expm1(-z), 16), -1/z, D("0.5"),
     2.5e-16 * 1e15, ulp(1e15), mp.nstr(1 / mp.expm1(D(1e-15)), 17))

step = Fraction(365, 364)
weight = 1 / step
show("w19", 1, 366, 365, 364, 2, step, weight, (1 - weight)*10 + weight*10,
     f'{ulp(10.0):.2e}', 10 + ulp(10.0))

show("w20", 4, old[0], new[0], old[0] + new[0], new[0] + new[0])


def wald_squared(i, j):
    p = Fraction(i + j, 15)
    if p == 0 or p == 1:
        return 0
    variance = p * (1 - p) * (Fraction(1, 9) + Fraction(1, 6))
    return (Fraction(i, 9) - Fraction(j, 6))**2 / variance


cutoff = wald_squared(1, 4)
weights = [0] * 16
for i in range(10):
    for j in range(7):
        if wald_squared(i, j) >= cutoff:
            weights[i+j] += comb(9, i) * comb(6, j)

# Express the symmetric probability as a polynomial in u = p(1-p).
# Expand u**k by multiplying by (p + (1-p))**(15-2*k).
coeff = []
for k in range(8):
    coeff.append(weights[k])
    for j in range(16 - 2*k):
        weights[k+j] -= coeff[k] * comb(15 - 2*k, j)
assert not any(weights)
roots = mp.polyroots([k * coeff[k] for k in range(7, 2, -1)])
candidates = [0, D("0.25")] + [u for u in roots if not u.imag and 0 < u < 0.25]
show("w21", 9, 6, 1, 4, 10*7, cutoff, coeff, 32, mp.nstr(D("0.0428468017358812") * D("1e-6"), 2))
for u in candidates:
    show("w21", mp.nstr(u, 10), mp.nstr(mp.polyval(coeff[::-1], u), 12))

offset = D("0.005")
show("w23", "J2000", 1, 0, offset, mp.nstr(mp.degrees(mp.atan2(offset, 1)), 5),
     mp.nstr(D("162.54424302521895") - D("162.268508642"), 5),
     mp.nstr(D("162.268508642") * D("1e-6"), 3))

value = mp.exp(4)
observed = D("54.59815003317238")
show("w24", 4, mp.nstr(value, 17), float(value), "2⁻⁵²", mp.nstr(value * 2**-52, 3),
     mp.nstr(observed - value, 3))

counts = [50, 60, 700]
n, k = sum(counts), len(counts)
alpha = D("1e-18")
q = 2 * mp.erfinv(1 - alpha/k)**2
first = counts[0]
root = mp.sqrt(q*q + 4*q*first*(1 - D(first)/n))
lower = (2*first + q - root) / (2*(n+q))
show("w25", counts, n, k, 5, "0.05", alpha, mp.nstr(q, 10), float(1 - alpha/k), mp.nstr(lower, 9),
     mp.nstr(D("0.01888689") * D("1e-6"), 3), 0.5 * 10**-8)

a, b = [1, 2, 3], [3, 2, 1]
diffs = [x - y for x, y in zip(a, b)]
wrapped = [x % 256 for x in diffs]
show("w26", a, b, diffs, list(map(abs, diffs)), max(map(abs, diffs)),
     8, 2**8, wrapped, max(wrapped))

population, draws = -1, 0
show("w27", population, draws, 0 if population < 0 or draws < 0 else 1,
     5, comb(5, 0))

n = 1448
dx, dy = ulp(1.81), ulp(0.576)
show("w28", n, 1.81, 0.576, 0, f'{dx:.2e}', f'{dy:.2e}', n*dx*dy / mp.sqrt(n*dx**2 * n*dy**2))
show("w29", n, n-1, 1.81, 1, 0, f'{dx:.11e}', mp.nstr(dx * mp.sqrt(D(n)/(n-1)), 12))
