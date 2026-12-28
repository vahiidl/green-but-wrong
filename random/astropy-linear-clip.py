# Random inputs for cases/astropy-linear-clip.case. See METHOD.md. Arguments: seed, then written or corrected.
# Pixels of several number types in [0, 1], any finite slope and intercept, every pixel compared. Corrected: float64 only, and offsets that nearly cancel the product.
import collections, math, sys, warnings
import numpy as np
from astropy.visualization import LinearStretch
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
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
    n = length(1, 50)
    style = rng.integers(3)
    if style == 0: pixels = rng.random(n)
    if style == 1: pixels = rng.choice([0.0, 5e-324, 0.25, 0.5, 1 - 2.0**-53, 1.0], n)
    if style == 2: pixels = 2.0 ** -rng.uniform(0, 1074, n)
    kind = str(rng.choice(["float64", "float32", "float16", "int64"]))
    first, slope = reals(1)
    second, offset = reals(1)
    if corrected and kind != "float64": return None
    if corrected and rng.random() < 0.3: second, offset = "near cancellation", [-float(pixels[0]) * slope[0] + rng.integers(2)]
    return f"{kind} pixels", (pixels.astype(kind).tolist(), kind, float(slope[0]), float(offset[0]))

def pair(pixels, kind, slope, offset):
    pixels = np.array(pixels, dtype=kind)
    got = LinearStretch(slope=slope, intercept=offset)(pixels, clip=True)
    want = np.array([min(1, max(0, p * slope + offset)) for p in pixels])
    if got.shape != want.shape:
        raise ValueError("one result per pixel required")
    i = int(np.argmax(got != want))
    return float(got[i]), float(want[i])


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
print(f"astropy-linear-clip: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
