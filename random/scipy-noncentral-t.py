# Random inputs for cases/scipy-noncentral-t.case. See METHOD.md. Arguments: seed, then written or corrected.
# Any positive degrees of freedom, finite noncentrality and probability strictly between 0 and 1. The case allows 1e-12 absolute as written. One draw over the whole range can take seconds, so they are few.
import collections, math, sys, warnings
import numpy as np
from scipy.special import nctdtr
from scipy.stats import nct
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL, ATOL = 10000, 1e-6, 0 if corrected else 1e-12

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


def positives(n):
    """The family name and n positive finite float64 values."""
    family = str(rng.choice(["small integers", "decimals", "ordinary", "whole range", "boundary"]))
    if family == "small integers": x = rng.integers(1, 11, n).astype(float)
    if family == "decimals": x = rng.integers(1, 1001, n) / 100
    if family == "ordinary": x = 10 ** rng.uniform(-3, 3, n)
    if family == "whole range":
        shared = rng.random() < 0.5
        x = rng.uniform(1, 2, n) * 2.0 ** rng.integers(-1022, 1024, 1 if shared else n)
    if family == "boundary": x = rng.choice([5e-324, 2.0**-1022, 1.0, sys.float_info.max], n)
    return family, x


def draw():
    names = ["ordinary", "small probability", "probability near one", "large noncentrality", "whole range"]
    family = str(rng.choice(names, p=[0.4, 0.25, 0.25, 0.098, 0.002]))
    df, shift, p = 10 ** rng.uniform(-1, 12), rng.uniform(-50, 50), rng.random()
    if rng.random() < 0.3: df, shift = float(rng.integers(1, 1000)), float(rng.integers(-3, 4))
    if family == "small probability": p = 10 ** -rng.uniform(0, 12 if rng.random() < 0.5 else 300)
    if family == "probability near one": p = 1 - 2.0 ** -int(rng.integers(1, 54))
    if family == "large noncentrality": shift = float(rng.choice([-1, 1])) * 10 ** rng.uniform(1.7, 5.3)
    if family == "whole range": df, shift = float(positives(1)[1][0]), float(reals(1)[1][0])
    if not 0 < p < 1: return None
    if corrected and not (0.1 <= df <= 1e12 and abs(shift) <= 1e4 and 1e-9 <= p <= 1 - 1e-9): return None
    return family, (df, shift, p)

def pair(df, shift, p):
    return float(nctdtr(df, shift, nct.ppf(p, df, shift))), p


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
        good = math.isfinite(a) and math.isfinite(b) and abs(a - b) <= RTOL * abs(b) + ATOL
        gap = 0.0 if a == b else abs(a - b) / abs(b) if b and math.isfinite(a) and math.isfinite(b) else math.inf
    except Exception as error:
        a, b, good, gap = f"{type(error).__name__}: {error}"[:120], "no error", False, math.inf
    drawn[family] += 1
    worst = max(worst, gap)
    if not good:
        failed[family] += 1
        failures.append(f"{a} against {b} for {inputs}")
print(f"scipy-noncentral-t: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
