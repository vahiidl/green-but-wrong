# Random inputs for cases/statsmodels-equivalence.case. See METHOD.md. Arguments: seed, then written or corrected.
# Any two counts out of 100 with a positive standard error, any symmetric margin up to 1.
import collections, math, sys, warnings
import numpy as np
from statsmodels.stats.proportion import tost_proportions_2indep
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0


def draw():
    counts = rng.integers(0, 101, 2).tolist() if rng.random() < 0.8 else rng.choice([0, 1, 50, 99, 100], 2).tolist()
    if set(counts) <= {0, 100}: return None
    family = str(rng.choice(["whole percent", "real", "tiny", "at the difference"]))
    margin = {"whole percent": int(rng.integers(1, 101)) / 100, "real": rng.random(), "tiny": 10 ** -rng.uniform(1, 300), "at the difference": abs(counts[0] - counts[1]) / 100}[family]
    if margin == 0: return None
    return f"margin {family}", (*counts, margin)

def pair(first, second, margin):
    test = tost_proportions_2indep(first, 100, second, 100, -margin, margin, method="wald")
    return float(test.pvalue), float(max(test.results_larger.pvalue, test.results_smaller.pvalue))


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
print(f"statsmodels-equivalence: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
