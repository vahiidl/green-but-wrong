# Random inputs for cases/1-xarray-weighted-mean.case. See METHOD.md. Arguments: seed, then written or corrected.
# Values of every number type, weights of every integer type that float64 holds exactly. Corrected: also readings that nearly cancel or come close to the limit.
import collections, math, sys, warnings
import numpy as np
import xarray as xr
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-9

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
    n = length(1, 1000)
    kind = str(rng.choice(["bool", "uint8", "int8", "uint16", "int16", "uint32", "int32", "uint64", "int64"]))
    top = 1 if kind == "bool" else int(np.iinfo(kind).max)
    style = rng.integers(3)
    if style == 0: weights = rng.integers(0, min(top, 5), n, endpoint=True)
    if style == 1: weights = rng.integers(0, min(top, 2**53), n, endpoint=True)
    if style == 2: weights = rng.choice([0, 1, top if top < 2**53 else (top + 1) // 2], n)
    values = str(rng.choice(["float64", "float64", "float32", "float16", "int64", "int32", "uint8", "bool"]))
    if values.startswith("float"):
        family, x = reals(n)
        with np.errstate(all="ignore"): x = x.astype(values)
        x = np.where(np.isfinite(x), x, np.finfo(values).max)
    elif values == "bool": x = rng.integers(0, 2, n).astype(bool)
    else: x = rng.integers(np.iinfo(values).min, np.iinfo(values).max, n, endpoint=True, dtype=values)
    if corrected and values == "float64" and rng.random() < 0.3 and weights[0]:
        family, x = "near a limit", rng.normal(size=n)
        x[0] = 0
        if rng.random() < 0.5: x[0] = -(x @ weights.astype(float)) * (1 + 10 ** rng.uniform(-16, -6)) / float(weights[0])
        else: x *= 1e308 * rng.uniform(0.5, 1) / max(np.abs(x) @ weights.astype(float), 1)
    if corrected:
        if values in ("float32", "float16") or sum(weights.tolist()) >= 2**63: return None
        if sum(abs(a) * b for a, b in zip(x.tolist(), weights.tolist())) > (1e308 if values == "float64" else 2**53): return None
    wide = "64-bit" if top > 2**32 else "up to 32-bit"
    return f"{values} values, {wide} weights", (x.tolist(), values, weights.tolist(), kind)

def mean(x, values, weights, kind):
    return xr.DataArray(np.array(x, dtype=values), dims="x").weighted(xr.DataArray(np.array(weights, dtype=kind), dims="x")).mean().item()

def pair(x, values, weights, kind):
    return mean(x, values, weights, kind), mean(x, values, weights, "float64")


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
print(f"xarray-weighted-mean: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
