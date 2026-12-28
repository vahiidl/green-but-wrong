# Random inputs for cases/2-pandas-rolling-variance.case. See METHOD.md. Arguments: seed, then written or corrected.
# Any finite values before a full window with at least two distinct finite values. pandas recomputes a window when a removal leaves less than about 2.2e-13 of the sum of squares, so some draws aim there.
import collections, math, sys, warnings
import numpy as np
import pandas as pd
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-2 if corrected else 1e-3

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


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(2, 100)
    family, window = reals(n)
    before, earlier = reals(length(1, 20))
    if len(set(window.tolist())) < 2: return None
    if rng.random() < 0.3:
        family += ", earlier value near the recompute limit"
        with np.errstate(all="ignore"): earlier = np.clip([np.std(window) * n**0.5 * 10 ** rng.uniform(5.5, 7.5)], 0, sys.float_info.max)
    if corrected: earlier = earlier[-1:]
    if corrected and (n > 15 or np.abs(np.r_[earlier, window]).max() > 1e150 or not 1e-150 < np.std(window, ddof=1) or np.abs(window).max() > 1e6 * np.std(window, ddof=1)): return None
    return f"window {family}", (earlier.tolist(), window.tolist())

def pair(earlier, window):
    n = len(window)
    return float(pd.Series(earlier + window).rolling(n).var().iloc[-1]), float(pd.Series(window).rolling(n).var().iloc[-1])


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
print(f"pandas-rolling-variance: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
