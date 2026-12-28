# Random inputs for cases/scipy-tukey-support.case. See METHOD.md. Arguments: seed, then written or corrected.
# Positive shape and scale over the whole float64 range.
import collections, math, sys, warnings
import numpy as np
from scipy.stats import tukeylambda
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 4e-16 if corrected else 0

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
    family, shape = positives(1)
    other, scale = positives(1)
    if corrected and not (1e-150 <= min(shape[0], scale[0]) and max(shape[0], scale[0]) <= 1e150): return None
    return f"shape {family}, scale {other}", (float(shape[0]), float(scale[0]))

def pair(shape, scale):
    return float(tukeylambda.support(shape, scale=scale)[1]), scale / shape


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
print(f"scipy-tukey-support: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
