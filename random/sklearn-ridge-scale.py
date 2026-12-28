# Random inputs for cases/sklearn-ridge-scale.case. See METHOD.md. Arguments: seed, then written or corrected.
# Ridge with an intercept, one to five predictors, any positive penalty, any finite targets and shift, any held-out row.
# Corrected: also sizes at both ends of the allowed range, targets opposite to the penalty, and values that differ only in their last digits.
import collections, math, sys, warnings
import numpy as np
from sklearn.linear_model import RidgeCV
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-10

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
    n, features = length(2, 60), int(rng.integers(1, 6))
    family, x = reals(n * features)
    other, y = reals(n)
    shift = float(reals(1)[1][0])
    if not np.isfinite(y + shift).all(): return None
    penalty = float(rng.choice([0.1, 1.0, 10.0])) if rng.random() < 0.5 else 10 ** rng.uniform(-8, 8)
    x, row = x.reshape(n, features), int(rng.integers(n))
    if corrected and rng.random() < 0.3:
        family = "at the edges"
        side = float(rng.choice([1e-6, 1e6]))
        penalty, target = side, 1 / side
        if rng.random() < 0.3: penalty, target = 10 ** rng.uniform(-6, 6, 2)
        close = lambda size: 1 + rng.integers(0, 4, size) * 2.0**-52
        x, y = [rng.normal(size=size) if rng.random() < 0.4 else rng.integers(0, 3, size).astype(float) if rng.random() < 0.5 else close(size) for size in ((n, features), n)]
        spread = ((x - x.mean(axis=0)) ** 2).sum()
        x *= rng.choice([1e-6, 1e6 / np.abs(x).max(), (999 * penalty / spread) ** 0.5 if spread else 1]) if x.any() else 1
        y *= target / (3 * np.abs(y).max() if target > 1 else np.abs(y)[y != 0].min()) if y.any() else 1
        shift = float(rng.choice([target, 2 * target, -target * (1 + 2.0**-50), 1e-6, 1e6]))
        if 1e-6 > np.abs(y[y != 0]).min(initial=1): y = np.where(np.abs(y) < 1e-6, 0, y)
    if corrected:
        top = max(np.abs(y).max(), np.abs(y + shift).max(), abs(shift))
        spread = x - x.mean(axis=0)
        sizes = np.abs(np.concatenate([x.ravel(), y, [shift, penalty]]))
        if not (((sizes == 0) | (1e-6 <= sizes) & (sizes <= 1e6)).all() and (spread**2).sum() <= 1000 * penalty and n > features): return None
        others = np.arange(n) != row
        spread = x[others] - x[others].mean(axis=0)
        slope = np.linalg.solve(spread.T @ spread + penalty * np.eye(features), spread.T @ (y[others] - y[others].mean()))
        if abs(y[others].mean() + (x[row] - x[others].mean(axis=0)) @ slope + shift) < top / 10: return None
    return f"predictors {family}", (x.tolist(), y.tolist(), shift, float(penalty), row)

def pair(x, y, shift, penalty, row):
    predict = lambda y: RidgeCV(alphas=[penalty], scoring="neg_mean_squared_error", store_cv_results=True).fit(np.array(x), y).cv_results_[row, 0].item()
    return predict(np.array(y) + shift), predict(np.array(y)) + shift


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
print(f"sklearn-ridge-scale: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
