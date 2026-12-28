# Random inputs for cases/scipy-integer-minimum.case. See METHOD.md. Arguments: seed, then written or corrected.
# int64 samples over the whole type and any offset that keeps every shifted value in range.
import collections, math, sys, warnings
import numpy as np
from scipy.stats import tmin
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(1, 1000)
    family = str(rng.choice(["small", "whole range", "above 2^53", "boundary"]))
    if family == "small": x = rng.integers(-10, 10, n, endpoint=True)
    if family == "whole range": x = rng.integers(-2**63, 2**63 - 1, n, endpoint=True)
    if family == "above 2^53": x = 2 ** int(rng.integers(53, 63)) + rng.integers(0, 5, n)
    if family == "boundary": x = rng.choice(np.array([-2**63, -2**63 + 1, 0, 2**63 - 2, 2**63 - 1]), n)
    low, high = -2**63 - int(x.min()), 2**63 - 1 - int(x.max())
    offset = int(rng.choice([low, high])) if rng.random() < 0.2 and max(-low, high) < 2**63 else low + int(rng.random() * (high - low))
    if not -2**63 <= offset < 2**63: return None
    return family, (x.tolist(), offset)

def pair(x, offset):
    x = np.array(x, dtype=np.int64)
    return int(tmin(x + np.int64(offset))) - offset, int(tmin(x))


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
print(f"scipy-integer-minimum: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
