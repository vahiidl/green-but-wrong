# Random inputs for cases/statsmodels-fdr-order.case. See METHOD.md. Arguments: seed, then written or corrected.
# Families of 1 to 500 valid p-values, with ties, zeros, ones and tiny values. Every hypothesis is compared.
import collections, math, sys, warnings
import numpy as np
from statsmodels.stats.multitest import fdrcorrection_twostage
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(1, 500)
    family = str(rng.choice(["uniform", "many small", "tiny", "ties", "boundary"]))
    if family == "uniform": p = rng.random(n)
    if family == "many small": p = rng.random(n) ** rng.uniform(1, 10)
    if family == "tiny": p = 10 ** -rng.uniform(0, 320, n)
    if family == "ties": p = rng.integers(0, 6, n) / 100
    if family == "boundary": p = rng.choice([0.0, 5e-324, 0.05 / n, 0.05, 1.0], n)
    return family, (p.tolist(),)

def pair(p):
    adjusted = lambda p: fdrcorrection_twostage(p, alpha=0.05, method="bky")[1]
    got, want = np.array(adjusted(p)), np.array(adjusted(p[::-1]))[::-1]
    if got.shape != (len(p),) or want.shape != got.shape:
        raise ValueError("one adjusted p-value per hypothesis required")
    # A jointly undefined position must not hide another position's error.
    undefined = (np.isnan(got) & np.isnan(want)) | ((got == want) & np.isinf(got))
    different = (got != want) & ~undefined
    i = int(np.argmax(different if different.any() else undefined))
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
print(f"statsmodels-fdr-order: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
