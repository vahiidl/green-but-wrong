# Random inputs for cases/pandas-quantile-bins.case. See METHOD.md. Arguments: seed, then written or corrected.
# Up to 2,000 bins, any start and any positive step. A rounded family is only equally spaced up to rounding.
# Corrected: also other number types, integers around 2^53 and beyond, and the full range. Values must stay distinct in float64.
import collections, math, sys, warnings
import numpy as np
import pandas as pd
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(2, 2000)
    family = str(rng.choice(["whole numbers", "quarters", "rounded decimals", "rounded reals", "whole range"]))
    k = np.arange(n + 1)
    if family == "whole numbers": x = int(rng.integers(-10**6, 10**6)) + int(rng.integers(1, 10**6)) * k
    if family == "quarters": x = int(rng.integers(-4000, 4000)) / 4 + int(rng.integers(1, 4000)) / 4 * k
    if family == "rounded decimals": x = int(rng.integers(-1000, 1000)) / 100 + int(rng.integers(1, 1000)) / 100 * k
    if family == "rounded reals": x = rng.normal() * 10 ** rng.uniform(-3, 6) + 10 ** rng.uniform(-6, 3) * k
    if family == "whole range": x = 2.0 ** int(rng.integers(-1060, 1000)) * k
    kind = x.dtype.name
    if corrected and rng.random() < 0.5:
        family = str(rng.choice(["around 2^53", "large integers", "narrow type", "float32", "full range"]))
        if family == "around 2^53": kind, x = "int64", 2**53 - int(rng.integers(0, n + 2)) + int(rng.integers(1, 4)) * k
        if family == "large integers":
            kind = str(rng.choice(["int64", "uint64"]))
            step = int(rng.choice([1, 1023, 1024, 1025, 2048, 2049]))
            x = [int(np.iinfo(kind).max) - step * int(i) for i in k[::-1]]
        if family == "narrow type":
            kind = str(rng.choice(["int8", "uint8", "int16", "int32"]))
            low, high = int(np.iinfo(kind).min), int(np.iinfo(kind).max)
            if n > high - low: return None
            x = low + int(rng.integers(1, (high - low) // n, endpoint=True)) * k
        if family == "float32": kind, x = "float32", (rng.normal() * 10 ** rng.uniform(-3, 3) + 10 ** rng.uniform(-3, 3) * k).astype("float32")
        if family == "full range": x = (2 * k / n - 1) * sys.float_info.max
    if not (np.diff(np.array(x, dtype=kind).astype(float)) > 0).all(): return None
    return family, (n, np.array(x, dtype=kind).tolist(), kind)

def pair(n, x, kind):
    return np.count_nonzero(pd.qcut(np.array(x, dtype=kind), n, labels=False) == 0), 2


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
print(f"pandas-quantile-bins: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
