# Random inputs for cases/astropy-masked-limit.case. See METHOD.md. Arguments: seed, then written or corrected.
# Images of one or two dimensions and any number type, some pixels not finite, at least one finite pixel visible.
import collections, math, sys, warnings
import numpy as np
from astropy.visualization import MinMaxInterval
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0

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
    shape = (length(1, 30),) if rng.random() < 0.5 else (length(1, 12), length(1, 12))
    n = math.prod(shape)
    kind = str(rng.choice(["float64", "float32", "float16", ">f4", "int64", "int16", "uint8", "uint64"]))
    family = "integers"
    if "f" in kind:
        family, x = reals(n)
        x = np.clip(x, np.finfo(kind).min, np.finfo(kind).max).astype(kind)
        if rng.random() < 0.3: x[rng.random(n) < 0.3] = rng.choice([np.nan, np.inf, -np.inf])
    else: x = rng.integers(np.iinfo(kind).min, np.iinfo(kind).max, n, endpoint=True, dtype=kind)
    mask = rng.random(n) < rng.random()
    if not np.isfinite(x[~mask]).any(): return None
    return f"{kind} {family}", (x.reshape(shape).tolist(), mask.reshape(shape).tolist(), kind)

def pair(pixels, mask, kind):
    pixels, mask = np.array(pixels, dtype=kind), np.array(mask)
    got = MinMaxInterval().get_limits(np.ma.array(pixels, mask=mask))[1]
    return got.item(), MinMaxInterval().get_limits(pixels[~mask])[1].item()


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
print(f"astropy-masked-limit: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
