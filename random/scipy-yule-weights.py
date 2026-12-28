# Random inputs for cases/scipy-yule-weights.case. See METHOD.md. Arguments: seed, then written or corrected.
# Binary rows of 4 to 200 features with all four joint outcomes, positive finite weights before and after scaling. Corrected: some weights are float32 readings, scaled in float64.
# Corrected: the distance itself must not underflow either.
import collections, math, sys, warnings
import numpy as np
from scipy.spatial.distance import cdist
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-12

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


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(4, 200)
    order = rng.permutation(n)
    left = np.concatenate([[0, 0, 1, 1], rng.integers(0, 2, n - 4)])[order]
    right = np.concatenate([[0, 1, 1, 0], rng.integers(0, 2, n - 4)])[order]
    family, weights = positives(n)
    if corrected and rng.random() < 0.3:
        family, weights = "float32 readings", rng.uniform(0.01, 5, n).astype("float32").astype(float)
    other, scale = positives(1)
    scaled = weights * scale[0]
    if not ((scaled > 0) & np.isfinite(scaled)).all(): return None
    if corrected and not (1e-150 <= min(weights.min(), scaled.min()) and max(weights.max(), scaled.max()) <= 1e150): return None
    if corrected:
        a, b, c, d = [weights[(left == i) & (right == j)].sum() for i in (1, 0) for j in (1, 0)]
        if b * c / (a * d + b * c) < 1e-290: return None
    return f"weights {family}, scale {other}", (left.tolist(), right.tolist(), weights.tolist(), float(scale[0]))

def pair(left, right, weights, scale):
    distance = lambda w: cdist([left], [right], metric="yule", w=w)[0, 0].item()
    return distance(np.array(weights) * scale), distance(np.array(weights))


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
print(f"scipy-yule-weights: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
