# Random inputs for cases/4-sklearn-median-error.case. See METHOD.md. Arguments: seed, then written or corrected.
# Any finite errors, one positive weight for all samples. Corrected: also float32 and integer data, and the largest weight allowed.
# Corrected: differences and their sums stay inside the number type.
import collections, math, sys, warnings
import numpy as np
from sklearn.metrics import median_absolute_error
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0 if corrected else 1e-9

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


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(1, 200)
    family, truth = reals(n)
    predicted = truth + reals(n)[1] if rng.random() < 0.5 else np.zeros(n)
    if not np.isfinite(predicted).all(): return None
    weights, w = positives(1)
    kind = "float64"
    if corrected and rng.random() < 0.4:
        kind = str(rng.choice(["float32", "float32", "int8", "int32", "int64"]))
        if kind == "float32": truth, predicted = truth.astype(kind), predicted.astype(kind)
        else: truth, predicted = (rng.integers(np.iinfo(kind).min // 4, np.iinfo(kind).max // 4, n, dtype=kind, endpoint=True) for _ in "ab")
    if corrected and "float" in kind and max(np.abs(truth).max(), np.abs(predicted).max()) > np.finfo(kind).max / 8: return None
    limit = 2**24 if kind == "float32" else 2**53
    if corrected and rng.random() < 0.3: weights, w = "largest allowed", [limit // n]
    if corrected and (w[0] != np.floor(w[0]) or w[0] * n > limit): return None
    return f"weight {weights}, {kind}", (truth.tolist(), predicted.tolist(), kind, float(w[0]))

def pair(truth, predicted, kind, weight):
    truth, predicted = np.array(truth, dtype=kind), np.array(predicted, dtype=kind)
    return float(median_absolute_error(truth, predicted, sample_weight=[weight] * len(truth))), float(median_absolute_error(truth, predicted))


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
print(f"sklearn-median-error: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
