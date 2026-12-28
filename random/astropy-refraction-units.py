# Random inputs for cases/astropy-refraction-units.case. See METHOD.md. Arguments: seed, then written or corrected.
# Any finite polar motion in seven angular units, any finite coefficient and random other arguments.
import collections, math, sys, warnings
import numpy as np
from astropy import units as u
from erfa.ufunc import apio
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-12

def reals(n):
    """The family name and n finite float64 values."""
    family = str(rng.choice(["small integers", "decimals", "ordinary", "offset", "whole range", "boundary"]))
    if family == "small integers": x = rng.integers(-10, 11, n).astype(float)
    if family == "decimals": x = rng.integers(-10000, 10001, n) / 100
    if family == "ordinary": x = rng.normal(size=n) * 10 ** rng.uniform(-3, 3)
    if family == "offset": x = rng.choice([-1, 1]) * 10 ** rng.uniform(0, 15) + rng.normal(size=n)
    if family == "whole range":
        shared = rng.random() < 0.5
        x = rng.choice([-1, 1], n) * rng.uniform(1, 2, n) * 2.0 ** rng.integers(-1022, 1024, 1 if shared else n)
    if family == "boundary":
        x = rng.choice([0.0, 1.0, -1.0, 5e-324, 2.0**-1022, sys.float_info.max, -sys.float_info.max], n)
        if rng.random() < 0.3: x = np.full(n, x[0])
    return family, x


def draw():
    family, a = reals(1)
    angle = float(reals(1)[1][0])
    if abs(angle) > 1e300: return None
    unit = str(rng.choice(["rad", "deg", "arcmin", "arcsec", "mas", "uas", "hourangle"]))
    return f"coefficient {family}", (angle, unit, float(a[0]), rng.uniform(-3, 3, 5).tolist(), rng.uniform(-1e4, 1e5))

def refraction(xp, a, angles, height):
    sp, theta, elong, phi, yp = np.array(angles) * u.rad
    return float(apio(sp, theta, elong, phi, height * u.m, xp, yp, a * u.rad, 0 * u.rad)["refa"].to_value(u.rad))

def pair(angle, unit, a, angles, height):
    xp = angle * u.rad
    return refraction(xp.to(unit), a, angles, height), refraction(xp, a, angles, height)


drawn, failed, undefined, worst, failures = collections.Counter(), collections.Counter(), 0, 0.0, []
for _ in range(200 * COUNT):
    if drawn.total() == COUNT: break
    family, inputs = draw() or (None, None)
    if family is None: continue
    try:
        a, b = pair(*inputs)
        if (a != a and b != b) or (a == b and abs(a) == math.inf):
            undefined += 1
            continue
        good = math.isfinite(a) and math.isfinite(b) and abs(a - b) <= RTOL * abs(b)
        gap = 0.0 if a == b else abs(a - b) / abs(b) if b and math.isfinite(a) and math.isfinite(b) else math.inf
    except Exception as error:
        a, b, good, gap = f"{type(error).__name__}: {error}"[:120], "no error", False, math.inf
    drawn[family] += 1
    worst = max(worst, gap)
    if not good:
        failed[family] += 1
        failures.append(f"{a} against {b} for {inputs}")
print(f"astropy-refraction-units: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
