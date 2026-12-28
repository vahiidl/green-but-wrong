# Random inputs for cases/3-sklearn-bayesian-ridge.case. See METHOD.md. Arguments: seed, then written or corrected.
# One nonconstant predictor, any finite response, positive integer weights, default priors and stopping.
# Corrected: compare at the same update, even if the second fit converges first.
import collections, math, sys, warnings
import numpy as np
from sklearn.linear_model import BayesianRidge
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-9 if corrected else 1e-3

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
    n = length(2, 100)
    family, x = reals(n)
    if len(set(x.tolist())) < 2: return None
    other, y = reals(n)
    if rng.random() < 0.5: y = x * rng.normal() + y
    if not np.isfinite(y).all(): return None
    weights = rng.integers(1, rng.choice([3, 10, 1000]), n, endpoint=True)
    if corrected:
        a, b = np.std(np.repeat(x, weights)), np.std(np.repeat(y, weights))
        if not (1e-50 < a and 1e-50 < b and np.abs(x).max() < min(1e50, 1000 * a) and np.abs(y).max() < min(1e50, 1000 * b)): return None
        if abs(np.corrcoef(np.repeat(x / a, weights), np.repeat(y / b, weights))[0, 1]) < 0.01: return None
    first = {}
    if corrected: first = dict(max_iter=int(rng.choice([1, 2, 5, 300])), tol=float(rng.choice([1e-1, 1e-3, 1e-10])))
    return f"predictor {family}", (x.tolist(), y.tolist(), weights.tolist(), first)

def pair(x, y, weights, settings):
    x = np.array(x).reshape(-1, 1)
    one = BayesianRidge(**settings).fit(x, y, sample_weight=np.array(weights))
    if corrected: settings = dict(max_iter=one.n_iter_, tol=5e-324)
    two = BayesianRidge(**settings).fit(np.repeat(x, weights, axis=0), np.repeat(y, weights))
    if corrected and two.n_iter_ < one.n_iter_:
        one = BayesianRidge(max_iter=two.n_iter_, tol=5e-324).fit(x, y, sample_weight=np.array(weights))
        if one.n_iter_ != two.n_iter_:
            raise ValueError(f"unequal updates: {one.n_iter_} vs {two.n_iter_}")
    return float(one.coef_[0]), float(two.coef_[0])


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
print(f"sklearn-bayesian-ridge: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
