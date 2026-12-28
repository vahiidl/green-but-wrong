# Random inputs for cases/dask-cumulative-product.case. See METHOD.md. Arguments: seed, then written or corrected.
# Positive factors of several number types whose truncated product fits in int64, any chunks, every element compared.
import collections, math, sys, warnings
import numpy as np
import dask.array as da
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT = 10000


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(1, 60)
    kind = str(rng.choice(["float64", "float32", "int64", "int32", "uint8"]))
    family = str(rng.choice(["below three", "below one possible", "one large", "whole range", "largest product"]))
    x = rng.integers(100, 300, n) / 100
    if family == "below one possible": x[rng.integers(n)] = rng.choice([0.5, 0.999, 5e-324, 1e-10])
    if family == "one large": x[rng.integers(n)] = 10 ** rng.uniform(0, 18)
    if family == "whole range": x = 10 ** rng.uniform(-3, 18, n)
    if family == "largest product": x = np.array([3.0**k for k in rng.multinomial(39, np.ones(n) / n)]) + 0.5 * rng.integers(2)
    x = np.clip(x, None, np.iinfo(kind).max if "int" in kind else None).astype(kind)
    if "int" in kind: x = np.maximum(x, 1)
    product, factors = 1, []
    for value in x:
        if not value > 0 or product * int(value) >= 2**63: break
        product *= int(value)
        factors.append(value.item())
    if not factors: return None
    cuts = sorted(set(rng.integers(1, len(factors) + 1, rng.integers(1, 8)).tolist()) | {0, len(factors)})
    return family, (factors, kind, tuple(b - a for a, b in zip(cuts, cuts[1:])))

def pair(factors, kind, chunks):
    x = np.array(factors, dtype=kind)
    got = da.cumprod(da.from_array(x, chunks=(chunks,)), dtype=np.int64).compute(scheduler="synchronous")
    want = np.cumprod(x, dtype=np.int64)
    # NumPy can round int64 to float before a mixed comparison.
    for a, b in zip(got.tolist(), want.tolist(), strict=True):
        if a != b:
            if isinstance(a, float) and a.is_integer(): a = int(a)
            return a, b
    return got[-1].item(), want[-1].item()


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
        good = a == b
        gap = 0.0 if a == b else abs(a - b) / abs(b) if b and math.isfinite(a) and math.isfinite(b) else math.inf
    except Exception as error:
        a, b, good, gap = f"{type(error).__name__}: {error}"[:120], "no error", False, math.inf
    drawn[family] += 1
    worst = max(worst, gap)
    if not good:
        failed[family] += 1
        failures.append(f"{a} against {b} for {inputs}")
print(f"dask-cumulative-product: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
